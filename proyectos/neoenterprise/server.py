# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
server.py — Servidor web local de NeoEnterprise.

Uso:
  pip install -r requirements.txt
  python server.py          → abre http://127.0.0.1:5000

La primera vez la web te pide tu API key (de Anthropic, de OpenAI o de las dos),
la guarda en .env y lo configura todo. No hace falta ejecutar nada más.

Dos motores, misma web:
  - Claude: Claude Managed Agents (agents.py)
  - GPT:    OpenAI Responses API (gpt_agent.py)
"""

import io
import json
import os
import queue
import re
import shutil
import sys
import tempfile
import threading
import time
import unicodedata

import anthropic
from flask import Flask, Response, abort, request, send_file, stream_with_context
from werkzeug.utils import secure_filename

import agents
import config
from presupuesto import budget_setting
from documentos import comprobar
from eventos import producir
import gpt_agent
import historial

PORT = int(os.environ.get("NEOENTERPRISE_PORT", "5000"))
ALLOWED_HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}

# Tope de gasto por conversación (en dólares, a precio de lista). Al alcanzarlo el agente
# se detiene en vez de seguir gastando. Cámbialo con NEOENTERPRISE_BUDGET_USD en el .env.
BUDGET_USD = budget_setting(config.read_setting("NEOENTERPRISE_BUDGET_USD", "3"))

# Solo se descargan estos tipos (lista blanca). El agente lee webs de terceros y un texto
# malicioso podría convencerle de generar un ejecutable, un documento con macros, un .html
# con código o un .zip: nada de eso llega nunca a tu ordenador.
DOWNLOAD_EXT = {".docx", ".xlsx", ".pptx", ".pdf", ".csv", ".md", ".txt",
                ".png", ".jpg", ".jpeg", ".gif", ".webp"}
MAX_MEMORIA_BYTES = 256 * 1024
SAFE_ID = re.compile(r"^[A-Za-z0-9_~-]{1,200}$")

# Solo se aceptan estos tipos al subir. El tipo se decide por la extensión, no por lo que diga
# el navegador. "image" y "pdf" van dentro del mensaje; "mount" se monta en el sandbox de
# Claude (solo lectura), porque la API no admite Word/Excel/PowerPoint como bloque de mensaje.
UPLOAD_TYPES = {
    ".pdf": ("application/pdf", "pdf"),
    ".png": ("image/png", "image"), ".jpg": ("image/jpeg", "image"),
    ".jpeg": ("image/jpeg", "image"), ".gif": ("image/gif", "image"), ".webp": ("image/webp", "image"),
    ".docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "mount"),
    ".xlsx": ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "mount"),
    ".pptx": ("application/vnd.openxmlformats-officedocument.presentationml.presentation", "mount"),
    ".csv": ("text/csv", "mount"), ".txt": ("text/plain", "mount"), ".md": ("text/markdown", "mount"),
}


def _upload_type(filename: str):
    return UPLOAD_TYPES.get(os.path.splitext(filename or "")[1].lower())


# Llamadas que el agente ha pausado esperando tu permiso: {session_id: {tool_use_id, ...}}.
# /confirm solo acepta ids de esta lista.
_pending_confirm: dict[str, set] = {}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024  # 32 MB por subida

_state = {"sync_notice": None, "claude": None, "gpt": None, "ids": agents.load_ids(),
          "demo": None}   # solo lo rellena demo.py
_setup_lock = threading.Lock()


def _safe_to_download(name: str) -> bool:
    return os.path.splitext(name or "")[1].lower() in DOWNLOAD_EXT


def claude_client():
    if _state["claude"] is None:
        key = config.load_api_key()
        if key:
            _state["claude"] = anthropic.Anthropic(api_key=key)
    return _state["claude"]


def gpt_client():
    if _state["gpt"] is None and gpt_agent.available():
        key = config.read_setting("OPENAI_API_KEY", "")
        if key and gpt_agent.validate_key(key) is None:
            _state["gpt"] = gpt_agent.make_client(key)
    return _state["gpt"]


def claude_ready() -> bool:
    if claude_client() is None or _state["ids"] is None:
        return False
    # Si agents.py o el modo de red cambiaron, actualiza los agentes una vez (sin coste de tokens).
    if agents.needs_sync(_state["ids"]):
        with _setup_lock:
            if agents.needs_sync(_state["ids"]):
                try:
                    _state["ids"] = agents.sync(claude_client(), log=app.logger.info)
                    _state["sync_notice"] = "Se han actualizado las instrucciones de los agentes de Claude."
                except Exception:
                    _state["sync_notice"] = ("No se completó la actualización de Claude. "
                                             "Revisa el servidor y reinicia para volver a intentarlo.")
                    app.logger.exception("No se pudieron actualizar los agentes; se usan los actuales")
                    _state["ids"].update(config_version=agents.CONFIG_VERSION,  # no reintentar en bucle
                                         network_mode=agents.network_mode())
    return True


def gpt_ready() -> bool:
    return gpt_client() is not None


def _not_ready(engine: str):
    name = "Claude" if engine == "claude" else "GPT"
    return {"error": f"El chat de {name} aún no está configurado.", "needs_setup": engine}, 409


# ── Seguridad: solo este ordenador ────────────────────────────────────────────
# El servidor escucha en 127.0.0.1, pero una web maliciosa abierta en tu
# navegador podría intentar enviarle peticiones. Rechazamos cualquier petición
# cuyo Host u Origin no sea la propia app (protege contra CSRF y DNS rebinding).

@app.before_request
def only_local():
    if request.host not in ALLOWED_HOSTS:
        abort(403)
    origin = request.headers.get("Origin")
    if origin and origin.split("://", 1)[-1] not in ALLOWED_HOSTS:
        abort(403)
    # Los navegadores modernos dicen de dónde viene cada petición: otra web, nunca.
    if request.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site"):
        abort(403)


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Cache-Control"] = resp.headers.get("Cache-Control", "no-store")
    # La página solo puede cargar sus scripts del CDN (con huella SRI) y hablar con este servidor.
    # img-src sin http(s): una respuesta manipulada no puede filtrar datos con una imagen externa.
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self'; "
        "font-src 'self' data:; object-src 'none'; base-uri 'none'; form-action 'self'; "
        "frame-ancestors 'none'"
    )
    return resp


def _api_error(exc: Exception):
    """Traduce errores de Anthropic u OpenAI a mensajes que cualquiera entiende."""
    name = type(exc).__name__
    provider = "OpenAI" if type(exc).__module__.startswith("openai") else "Anthropic"
    status = getattr(exc, "status_code", 500)
    msg = getattr(exc, "message", None) or str(exc)
    if name == "AuthenticationError":
        return {"error": f"La API key de {provider} no es válida o ha sido revocada."}, 401
    if name == "PermissionDeniedError":
        extra = " a Managed Agents (beta) o" if provider == "Anthropic" else ""
        return {"error": f"Tu cuenta de {provider} no tiene acceso{extra} a este modelo."}, 403
    if name == "NotFoundError" and provider == "Anthropic":
        return {"error": "No se encontró el recurso (¿se borraron los agentes?). Borra neoenterprise_ids.json y recarga."}, 404
    if name == "RateLimitError":
        if "quota" in msg.lower() or "credit" in msg.lower():
            return {"error": f"Tu cuenta de {provider} no tiene saldo. Añádelo en la sección de facturación."}, 402
        return {"error": "Límite de uso alcanzado. Espera un momento y vuelve a intentarlo."}, 429
    if name in ("APIConnectionError", "APITimeoutError"):
        return {"error": f"Sin conexión con {provider}. Revisa tu red o firewall."}, 503
    if hasattr(exc, "status_code"):
        if "credit" in msg.lower():
            return {"error": f"Tu cuenta de {provider} no tiene saldo."}, 402
        return {"error": msg}, status
    app.logger.exception("Error inesperado")
    return {"error": "Error interno. Mira la ventana del servidor para más detalles."}, 500


# ── Primer arranque ───────────────────────────────────────────────────────────

@app.route("/status")
def status():
    return {
        "demo": _state["demo"],
        "has_key": claude_client() is not None,
        "sync_notice": _state["sync_notice"],
        "provisioned": _state["ids"] is not None,
        "gpt_available": gpt_agent.available(),
        "gpt_ready": gpt_ready(),
        "gpt_models": gpt_agent.models(),
    }


@app.route("/setup", methods=["POST"])
def setup():
    """Recibe la key de Anthropic, la de OpenAI o ambas. Comprueba cada una antes de guardarla."""
    data = request.get_json(silent=True) or {}
    key = str(data.get("api_key") or "").strip()
    okey = str(data.get("openai_api_key") or "").strip()

    with _setup_lock:
        if okey:
            if not gpt_agent.available():
                return {"error": "Falta la librería de OpenAI: ejecuta  pip install -r requirements.txt"}, 400
            problem = gpt_agent.validate_key(okey)
            if problem:
                return {"error": problem}, 400
            candidate = gpt_agent.make_client(okey)
            try:
                gpt_agent.check_key(candidate)
            except Exception as exc:
                return _api_error(exc)
            config.save_setting("OPENAI_API_KEY", okey)
            _state["gpt"] = candidate

        if key:
            problem = config.validate_key(key)
            if problem:
                return {"error": problem}, 400
            candidate = anthropic.Anthropic(api_key=key)
            try:
                candidate.models.list(limit=1)  # comprobación gratuita de que la key funciona
            except Exception as exc:
                return _api_error(exc)
            config.save_api_key(key)
            _state["claude"] = candidate

        if not key and not okey and claude_client() is None:
            return {"error": "Pega al menos una API key para continuar."}, 400

        # Los agentes de Claude se crean una sola vez, en cuanto hay key de Anthropic.
        if claude_client() is not None and _state["ids"] is None:
            try:
                _state["ids"] = agents.provision(claude_client(), log=app.logger.info)
            except Exception as exc:
                return _api_error(exc)

    return {"ok": True}


# ── Routing inteligente Opus / Sonnet ─────────────────────────────────────────

OPUS_KEYWORDS = [
    # Documentos
    "plan de empresa", "plan empresa", "business plan", "memoria tecnica",
    "excel", "xlsx", "hoja de calculo", "modelo financiero", "proyecciones",
    "powerpoint", "pptx", "pitch deck", "presentacion", "slides", "diapositivas",
    "word", "docx", "informe", "pdf",
    # Análisis profundo
    "investigacion de mercado", "analisis de mercado", "estudio de mercado",
    "analisis competencia", "benchmarking", "due diligence",
    "flujo de caja", "cashflow", "p&l", "cuenta de resultados",
    "break-even", "punto de equilibrio", "unit economics", "ltv", "cac",
    # Estrategia
    "modelo de negocio", "business model", "lean canvas", "business model canvas",
    "go-to-market", "estrategia de lanzamiento", "plan de marketing",
    "plan financiero", "plan operativo", "plan de ventas",
    # Financiación
    "subvencion", "subvenciones", "ayudas", "ayudas publicas", "ayuda publica",
    "financiacion publica", "beca", "becas", "convocatoria", "convocatorias",
    "enisa", "cdti", "kit digital", "horizon europe", "next generation",
    "eic accelerator", "neotec", "feder", "prtr",
    "ronda de inversion", "pre-seed", "seed round", "serie a",
    "inversores", "venture capital", "business angel",
    # Producto
    "producto minimo viable", "mvp completo", "roadmap",
]


def _normalize(text: str) -> str:
    """Minúsculas y sin tildes, para comparar de forma robusta."""
    return "".join(
        c for c in unicodedata.normalize("NFD", text.lower())
        if unicodedata.category(c) != "Mn"
    )


# Palabras completas: "cac" no debe saltar con "cacao", ni "beca" con "biblioteca".
_OPUS_RE = re.compile(r"\b(" + "|".join(re.escape(_normalize(kw)) for kw in OPUS_KEYWORDS) + r")\b")


def classify_message(text: str) -> str:
    """'opus' si la tarea es compleja, 'sonnet' si es una consulta rápida."""
    if _OPUS_RE.search(_normalize(text)):
        return "opus"
    if len(text) > 400 and text.count("\n") > 3:
        return "opus"
    return "sonnet"


@app.route("/classify", methods=["POST"])
def classify_route():
    data = request.get_json(silent=True) or {}
    return {"model": classify_message(str(data.get("text", ""))[:20000])}

# ── Chat ──────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_file(os.path.join(config.BASE_DIR, "chat.html"))


def _budget() -> dict:
    if BUDGET_USD <= 0:
        return {}  # 0 = sin tope
    cents = str(max(1, round(BUDGET_USD * 100)))
    return {"budget": {"type": "limit", "max_list_cost": {"amount": cents, "currency": "USD"}}}


@app.route("/new-session", methods=["POST"])
def new_session():
    data = request.get_json(silent=True) or {}
    tier = data.get("model") if data.get("model") in ("opus", "sonnet") else "opus"
    title = str(data.get("title") or "")[:80]

    if data.get("engine") == "gpt":
        if not gpt_ready():
            return _not_ready("gpt")
        sid = gpt_agent.new_session(gpt_client(), tier)
        historial.create(sid, "gpt", tier, title)
        return {"session_id": sid}

    if not claude_ready():
        return _not_ready("claude")
    ids = _state["ids"]
    agent = {"type": "agent", "id": ids[tier]["agent_id"], "version": ids[tier]["agent_version"]}
    client = claude_client()
    try:
        try:
            # Herramientas asíncronas: el agente sigue trabajando mientras busca en la web.
            session = client.beta.sessions.create(
                agent=agent,
                environment_id=ids["environment_id"],
                title="NeoEnterprise",
                # extra_body: funciona también con versiones del SDK anteriores a estos campos
                extra_body={"async_tools": {"type": "enabled"}, **_budget()},
            )
        except anthropic.BadRequestError as exc:
            if "async_tools" not in str(exc):
                raise
            session = client.beta.sessions.create(
                agent=agent, environment_id=ids["environment_id"], title="NeoEnterprise",
                extra_body=_budget(),
            )
    except Exception as exc:
        return _api_error(exc)

    historial.create(session.id, "claude", tier, title)
    return {"session_id": session.id}


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return {"error": "No se recibió ningún archivo"}, 400
    f = request.files["file"]
    kind = _upload_type(f.filename)
    if kind is None:
        allowed = ", ".join(sorted(UPLOAD_TYPES))
        return {"error": f"Tipo de archivo no admitido. Puedes subir: {allowed}"}, 415
    mime, kind = kind
    try:
        if request.form.get("engine") == "gpt":
            if not gpt_ready():
                return _not_ready("gpt")
            file_id = gpt_agent.upload(gpt_client(), f.filename, f.stream, mime)
        else:
            if not claude_ready():
                return _not_ready("claude")
            file_id = claude_client().beta.files.upload(file=(f.filename, f.stream, mime)).id
    except Exception as exc:
        return _api_error(exc)
    return {"file_id": file_id, "filename": f.filename, "mime_type": mime, "kind": kind}


def _clean_files(files) -> list:
    """Valida lo que manda el navegador: ids seguros y tipo recalculado por la extensión."""
    out = []
    for fi in files if isinstance(files, list) else []:
        if not isinstance(fi, dict):
            continue
        name = str(fi.get("filename") or "")
        t = _upload_type(name)
        if t and SAFE_ID.match(str(fi.get("file_id") or "")):
            out.append({"file_id": fi["file_id"], "filename": name, "mime_type": t[0], "kind": t[1]})
    return out


def _claude_content(client, session_id: str, message: str, files: list) -> list:
    content, mounted = [], []
    for fi in files:
        if fi["kind"] == "image":
            content.append({"type": "image", "source": {"type": "file", "file_id": fi["file_id"]}})
        elif fi["kind"] == "pdf":
            content.append({
                "type": "document",
                "source": {"type": "file", "file_id": fi["file_id"]},
                "title": fi["filename"],
            })
        else:
            name = secure_filename(fi["filename"]) or fi["file_id"]
            client.beta.sessions.resources.add(
                session_id, type="file", file_id=fi["file_id"], mount_path=f"/{name}")
            mounted.append(f"/mnt/session/uploads/{name}")
    if mounted:
        content.append({"type": "text", "text": "Archivos adjuntos (solo lectura): " + ", ".join(mounted)})
    if message:
        content.append({"type": "text", "text": message})
    return content or [{"type": "text", "text": ""}]


def _claude_events(session_id: str, message: str, files: list):
    """Traduce los eventos de Managed Agents al formato común de la web."""
    client = claude_client()
    content = _claude_content(client, session_id, message, files)
    pending = _pending_confirm.setdefault(session_id, set())
    with client.beta.sessions.events.stream(session_id=session_id) as stream:
        client.beta.sessions.events.send(
            session_id=session_id,
            events=[{"type": "user.message", "content": content}],
        )
        for event in stream:
            if event.type == "agent.message":
                for block in event.content:
                    if block.type == "text":
                        yield {"type": "text", "text": block.text}
            elif event.type in ("agent.tool_use", "agent.mcp_tool_use"):
                name, tool_input = getattr(event, "name", ""), getattr(event, "input", {})
                yield {"type": "tool_use", "name": name, "input": tool_input}
                if getattr(event, "evaluated_permission", None) == "ask":
                    # Anthropic no lo ha visto claro: el agente espera a que tú decidas.
                    pending.add(event.id)
                    yield {"type": "confirm", "id": event.id, "name": name, "input": tool_input}
            elif event.type == "session.status_idle":
                stop = getattr(getattr(event, "stop_reason", None), "type", None)
                if stop == "requires_action":
                    continue  # el agente espera algo más: seguimos escuchando
                if stop == "budget_reached":
                    yield {"type": "error", "message":
                           f"Esta conversación ha llegado a su tope de gasto ({BUDGET_USD:g} $). "
                           "Abre una sesión nueva o sube NEOENTERPRISE_BUDGET_USD en el .env."}
                    return
                yield {"type": "done"}
                return
            elif event.type == "session.status_terminated":
                yield {"type": "terminated"}
                return


def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False, default=str)}\n\n"


def _ensure_gpt_session(session_id: str) -> bool:
    """Tras reiniciar la app, recupera el chat de GPT desde el historial guardado."""
    if gpt_agent.has_session(session_id):
        return True
    conv = historial.get(session_id)
    return bool(conv) and gpt_agent.restore_session(session_id, conv.get("gpt_state"))


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    session_id = str(data.get("session_id") or "")
    if not SAFE_ID.match(session_id):
        return {"error": "Sesión no válida"}, 400
    message, files = str(data.get("message", "")), _clean_files(data.get("files"))
    # display: lo que se ve (y se guarda) como mensaje tuyo; None = mensaje interno.
    display = data.get("display")
    display = str(display)[:20000] if isinstance(display, str) else None
    record = data.get("record", True) is not False

    merge = data.get("merge")
    if merge is not None:
        if (not isinstance(merge, list) or len(merge) != 2 or not all(isinstance(m, str) for m in merge)
                or merge[0] == merge[1] or not all(historial.get(m) for m in merge)):
            return {"error": "Elige dos conversaciones distintas para fusionar."}, 400
        message, files = historial.merge_prompt(*merge), []
        titles = [historial.get(m)["title"] for m in merge]
        display = f"🔀 Fusionar «{titles[0]}» + «{titles[1]}»"

    if gpt_agent.is_gpt_session(session_id):
        if not gpt_ready():
            return _not_ready("gpt")
        if not _ensure_gpt_session(session_id):
            return {"error": "Esta conversación de GPT ya no se puede continuar. Abre una nueva."}, 404
        source = lambda: gpt_agent.stream_chat(gpt_client(), session_id, message, files, BUDGET_USD)
    else:
        if not claude_ready():
            return _not_ready("claude")
        source = lambda: _claude_events(session_id, message, files)

    def generate():
        # Cola + hilo: así podemos mandar keepalives cada 20 s mientras el agente
        # genera documentos largos sin que el navegador corte la conexión.
        events = queue.Queue()

        def guardar_estado():
            if gpt_agent.is_gpt_session(session_id):
                historial.set_gpt_state(session_id, gpt_agent.export_state(session_id))

        threading.Thread(target=producir, args=(source, events, guardar_estado), daemon=True).start()
        if record and display:
            historial.add_message(session_id, "user", display, title_from=display)
        answer = []

        def save_answer():
            if record:
                historial.add_message(session_id, "assistant", "".join(answer))

        while True:
            try:
                item = events.get(timeout=20)
            except queue.Empty:
                yield ": keepalive\n\n"
                continue
            if item is None:
                save_answer()
                yield _sse({"type": "done"})
                break
            if isinstance(item, Exception):
                save_answer()
                body, _ = _api_error(item)
                yield _sse({"type": "error", "message": body["error"]})
                break
            if item["type"] == "confirm":
                answer.append("\n\n")   # el texto de después de un permiso va en otro párrafo
            elif item["type"] == "text":
                answer.append(item["text"])
            yield _sse(item)
            if item["type"] in ("done", "terminated", "error"):
                save_answer()
                break

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.route("/confirm", methods=["POST"])
def confirm():
    """Respuesta del usuario a una herramienta pausada: Permitir o Denegar."""
    data = request.get_json(silent=True) or {}
    session_id, tool_use_id = str(data.get("session_id") or ""), str(data.get("tool_use_id") or "")
    if tool_use_id not in _pending_confirm.get(session_id, set()):
        return {"error": "No hay ninguna acción pendiente con ese id."}, 404
    if not claude_ready():
        return _not_ready("claude")
    allow = data.get("allow") is True
    event = {"type": "user.tool_confirmation", "tool_use_id": tool_use_id,
             "result": "allow" if allow else "deny"}
    if not allow:
        event["deny_message"] = "El usuario ha denegado esta acción. Sigue sin ella o propón otra forma."
    try:
        claude_client().beta.sessions.events.send(session_id=session_id, events=[event])
    except Exception as exc:
        return _api_error(exc)
    _pending_confirm[session_id].discard(tool_use_id)
    return {"ok": True}


# ── Memoria del emprendedor (solo en tu ordenador, compartida por los dos chats) ──

@app.route("/memoria", methods=["GET"])
def get_memoria():
    if os.path.exists(config.MEMORIA_FILE):
        with open(config.MEMORIA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


@app.route("/memoria", methods=["POST"])
def save_memoria():
    if (request.content_length or 0) > MAX_MEMORIA_BYTES:
        return {"error": "La memoria es demasiado grande."}, 413
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Formato no válido"}, 400
    with open(config.MEMORIA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return {"ok": True}


# ── Historial de conversaciones (solo en tu ordenador: conversaciones.json) ──

@app.route("/conversations")
def list_conversations():
    return {"conversations": historial.summaries()}


@app.route("/conversations/<session_id>", methods=["GET", "DELETE"])
def conversation(session_id):
    if not SAFE_ID.match(session_id):
        return {"error": "Conversación no válida"}, 400
    if request.method == "DELETE":
        # Se borra de tu ordenador. En Anthropic/OpenAI se rige por su política de retención.
        return ({"ok": True} if historial.delete(session_id) else ({"error": "No existe"}, 404))
    conv = historial.get(session_id)
    if conv is None:
        return {"error": "No existe"}, 404
    return {"id": session_id, "engine": conv["engine"], "tier": conv["tier"],
            "title": conv["title"], "messages": conv["messages"]}


# ── Archivos generados por el agente ──────────────────────────────────────────

@app.route("/files/<session_id>")
def list_files(session_id):
    if not SAFE_ID.match(session_id):
        return {"files": []}
    gpt = gpt_agent.is_gpt_session(session_id)
    if not (gpt_ready() if gpt else claude_ready()):
        return {"files": []}
    # Los archivos tardan unos segundos en aparecer tras terminar el turno: reintentamos.
    try:
        if gpt and not _ensure_gpt_session(session_id):
            return {"files": []}
        for attempt in range(3):
            if gpt:
                found = gpt_agent.list_files(gpt_client(), session_id)
            else:
                listing = claude_client().beta.files.list(
                    scope_id=session_id, betas=["managed-agents-2026-04-01"],
                )
                found = [{"id": f.id, "name": f.filename} for f in listing.data
                         if getattr(f, "downloadable", True)]
            result = [f for f in found if _safe_to_download(f["name"])]
            if result or attempt == 2:
                return {"files": result}
            time.sleep(1.5)
    except Exception as exc:
        body, _ = _api_error(exc)
        return {"files": [], "error": body["error"]}


@app.route("/download/<file_id>/<filename>")
def download_file(file_id, filename):
    if not SAFE_ID.match(file_id):
        return {"error": "Archivo no válido"}, 400
    safe_name = secure_filename(filename) or "descarga"
    if not _safe_to_download(safe_name) or not _safe_to_download(filename):
        return {"error": "Tipo de archivo bloqueado por seguridad."}, 403
    tmp_dir = tempfile.mkdtemp(prefix="neoenterprise-")
    tmp_path = os.path.join(tmp_dir, safe_name)
    try:
        if gpt_agent.is_gpt_file(file_id):
            if not gpt_ready():
                return _not_ready("gpt")
            gpt_agent.download(gpt_client(), file_id, tmp_path)
        else:
            if not claude_ready():
                return _not_ready("claude")
            claude_client().beta.files.download(file_id).write_to_file(tmp_path)
        problema = comprobar(tmp_path)
        if problema:
            return {"error": problema + " Pide al agente que lo genere de nuevo."}, 422
        with open(tmp_path, "rb") as f:
            data = io.BytesIO(f.read())
    except Exception as exc:
        return _api_error(exc)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)  # no queda copia en la carpeta temporal
    return send_file(data, as_attachment=True, download_name=safe_name,
                     mimetype="application/octet-stream")


# ── Arranque ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # La consola de Windows usa cp1252 y revienta con algunos caracteres.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    # Limpia descargas temporales de arranques anteriores.
    tmp = tempfile.gettempdir()
    for d in os.listdir(tmp):
        if d.startswith("neoenterprise-"):
            shutil.rmtree(os.path.join(tmp, d), ignore_errors=True)

    print("=" * 50)
    print(f"  NeoEnterprise  ->  http://127.0.0.1:{PORT}")
    if not claude_ready() and not gpt_ready():
        print("  Primer arranque: abre la web y pega tu API key.")
    print("  Ctrl+C para parar el servidor")
    print("=" * 50)
    app.run(host="127.0.0.1", port=PORT, threaded=True)
