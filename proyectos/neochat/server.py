# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
server.py: servidor web local de NeoChat.

Uso:
  pip install -r requirements.txt
  python server.py          -> abre http://127.0.0.1:5050

La primera vez, la web te pide tu API key de Anthropic, la de OpenAI o las dos.
"""

import io
import json
import logging
import os
import queue
import sys
import threading
import time
import uuid

from flask import Flask, Response, abort, request, send_file, send_from_directory

import almacen
import config
import contexto
import conversar
import modelos

PORT = int(os.environ.get("NEOCHAT_PORT", "5050"))
ALLOWED_HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
MB = 1024 * 1024
# extensión: (tipo, clase, tamaño máximo). El tipo se decide por la extensión, no por lo que diga el navegador.
UPLOADS = {
    ".png": ("image/png", "image", 5 * MB), ".jpg": ("image/jpeg", "image", 5 * MB),
    ".jpeg": ("image/jpeg", "image", 5 * MB), ".gif": ("image/gif", "image", 5 * MB),
    ".webp": ("image/webp", "image", 5 * MB), ".pdf": ("application/pdf", "pdf", 20 * MB),
    ".txt": ("text/plain", "text", MB), ".md": ("text/plain", "text", MB), ".csv": ("text/plain", "text", MB),
}
MAX_FILES = 10
MAX_TEXT = 200_000

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 21 * MB
log = logging.getLogger("neochat")

_clients: dict = {}
_jobs: dict = {}                 # conversación -> trabajo en marcha
_lock = threading.Lock()


def clients() -> dict:
    with _lock:
        for provider, engine in conversar.ENGINES.items():
            if _clients.get(provider) is None:
                key = config.load_key(provider)
                _clients[provider] = engine.make_client(key) if key else None
        return dict(_clients)


# ── Seguridad: solo este ordenador ────────────────────────────────────────────
# El servidor solo escucha en 127.0.0.1, pero una web maliciosa abierta en tu navegador
# podría intentar enviarle peticiones. Se rechaza todo lo que no venga de la propia app.

@app.before_request
def only_local():
    origin = request.headers.get("Origin")
    if (request.host not in ALLOWED_HOSTS
            or (origin and origin.split("://", 1)[-1] not in ALLOWED_HOSTS)
            or request.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site")):
        abort(403)


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Cache-Control"] = "no-store"
    # Sin código incrustado en la página, y sin imágenes externas: una respuesta manipulada no
    # puede ejecutar nada ni mandar tus datos fuera con una imagen.
    resp.headers["Content-Security-Policy"] = (
        "default-src 'none'; script-src 'self' https://cdn.jsdelivr.net; style-src 'self'; "
        "img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
    return resp


@app.errorhandler(413)
def too_big(_):
    return {"error": "El archivo es demasiado grande: el máximo es 20 MB."}, 413


def error_text(exc: Exception) -> str:
    """Traduce los errores de Anthropic y OpenAI a algo que se entienda."""
    name, module = type(exc).__name__, type(exc).__module__
    provider = "OpenAI" if module.startswith("openai") else "Anthropic"
    msg = getattr(exc, "message", None) or str(exc)
    if name == "AuthenticationError":
        return f"La API key de {provider} no es válida o se ha revocado. Cámbiala en Ajustes."
    if name in ("APIConnectionError", "APITimeoutError"):
        return f"No hay conexión con {provider}. Revisa tu internet."
    if name in ("PermissionDeniedError", "NotFoundError"):
        return f"Tu cuenta de {provider} no tiene acceso a este modelo. Elige otro."
    if any(w in msg.lower() for w in ("credit balance", "insufficient_quota", "exceeded your current quota")):
        return f"Tu cuenta de {provider} no tiene saldo. Añádelo en su web, en la sección de facturación."
    if name == "RateLimitError":
        return f"{provider} ha recibido demasiadas peticiones seguidas. Espera un minuto y repite."
    if getattr(exc, "status_code", 0) >= 500:
        return f"{provider} está saturado o tiene un problema. Espera un momento y repite."
    if hasattr(exc, "status_code"):
        return f"{provider} no ha aceptado la petición: {msg[:300]}"
    log.error("Error inesperado", exc_info=exc)
    return msg[:300] if isinstance(exc, RuntimeError) else "Error interno. Mira la ventana del servidor para más detalles."


def body() -> dict:
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


# ── Página y estado ───────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_file(os.path.join(config.BASE_DIR, "chat.html"))


@app.route("/static/<path:name>")
def static_files(name):
    return send_from_directory(os.path.join(config.BASE_DIR, "static"), name)


@app.route("/state")
def state():
    return {
        "ready": {p: c is not None for p, c in clients().items()},
        "models": [{"id": m, **{k: d[k] for k in ("provider", "name", "for", "in", "out")}}
                   for m, d in modelos.MODELS.items()],
        "defaults": modelos.DEFAULTS, "pairs": modelos.PAIRS, "settings": config.settings(),
        "demo": config.DEMO,
    }


@app.route("/keys", methods=["POST"])
def keys():
    """Comprueba cada key con su proveedor (gratis) antes de guardarla."""
    if config.DEMO:
        return {"error": "La demo no usa API keys. Abre NeoChat normal para conectar las tuyas."}, 400
    data, saved = body(), []
    for provider, engine in conversar.ENGINES.items():
        key = str(data.get(provider) or "").strip()
        if not key:
            continue
        problem = config.validate_key(provider, key)
        if problem:
            return {"error": problem}, 400
        try:
            client = engine.make_client(key)
            engine.check_key(client)
        except Exception as exc:
            return {"error": error_text(exc)}, 400
        config.save_key(provider, key)
        with _lock:
            _clients[provider] = client
        saved.append(provider)
    return {"saved": saved} if saved else ({"error": "Pega al menos una API key."}, 400)


@app.route("/settings", methods=["POST"])
def settings():
    problem = config.save_settings({k: v for k, v in body().items() if k != "next_synth"})
    return ({"error": problem}, 400) if problem else {"settings": config.settings()}


# ── Conversaciones ────────────────────────────────────────────────────────────

@app.route("/conversations")
def conversations():
    return {"conversations": almacen.summaries()}


@app.route("/conversations/<cid>", methods=["GET", "PATCH", "DELETE"])
def conversation(cid):
    conv = almacen.get(cid)
    if conv is None:
        return {"error": "Ese chat ya no existe."}, 404
    if request.method == "DELETE":
        if cid in _jobs:
            return {"error": "Este chat está respondiendo. Detenlo antes de borrarlo."}, 409
        almacen.delete(cid)
        return {"ok": True}
    if request.method == "PATCH":
        changes, data = {}, body()
        if "title" in data:
            title = " ".join(str(data["title"]).split())[:60]
            if not title:
                return {"error": "Escribe un nombre para el chat."}, 400
            changes["title"] = title
        if "cap" in data:
            _, low, high = config.NUMBERS["default_cap"]
            changes["cap"] = config.number(data["cap"], low, high)
            if changes["cap"] is None:
                return {"error": f"El tope debe estar entre {low:g} y {high:g} $."}, 400
        conv = almacen.update(cid, lambda c: c.update(changes))
    return {**conv, "context": contexto.context_tokens(conv), "busy": cid in _jobs}


# ── Adjuntos ──────────────────────────────────────────────────────────────────

def _real_image_type(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    if f is None:
        return {"error": "No ha llegado ningún archivo."}, 400
    name = os.path.basename((f.filename or "").replace("\\", "/")).lstrip(". ")[-150:]
    kind = UPLOADS.get(os.path.splitext(name)[1].lower())
    if kind is None:
        return {"error": "Ese tipo de archivo no se admite. Puedes adjuntar imágenes, PDF, TXT, MD y CSV."}, 415
    mime, kind, limit = kind
    data = f.read(limit + 1)
    if len(data) > limit:
        return {"error": f"«{name}» supera el máximo de {limit // MB} MB para ese tipo de archivo."}, 413
    if kind == "image":
        mime = _real_image_type(data)
    if not data or mime is None or (kind == "pdf" and b"%PDF-" not in data[:1024]):
        return {"error": f"«{name}» está vacío o dañado."}, 400
    meta = almacen.save_file(name, mime, kind, data, contexto.file_tokens(kind, data))
    return {k: meta[k] for k in ("id", "name", "kind", "tokens")}


@app.route("/file/<fid>")
def file(fid):
    meta = almacen.file_meta(fid)
    data = almacen.file_data(fid) if meta else None
    if data is None:
        return {"error": "Ese archivo ya no existe."}, 404
    # Siempre como descarga: nada se abre dentro de la app.
    return send_file(io.BytesIO(data), as_attachment=True, download_name=meta["name"],
                     mimetype="application/octet-stream")


# ── Chat ──────────────────────────────────────────────────────────────────────

def _check_request(data: dict, ready: dict):
    """Valida lo que manda el navegador. Devuelve (petición, None) o (None, error)."""
    mode = data.get("mode")
    req = {"mode": mode, "web": data.get("web") is not False, "docs": data.get("docs") is True,
           "redo": data.get("redo") is True, "model": str(data.get("model")), "pair": str(data.get("pair"))}
    if not any(ready.values()):
        return None, "Añade una API key en Ajustes para empezar."
    if mode == "manual":
        if req["model"] not in modelos.MODELS:
            return None, "Elige un modelo."
        provider = modelos.provider(req["model"])
        if not ready[provider]:
            return None, f"Añade tu API key de {config.PROVIDERS[provider][2]} en Ajustes para usar {conversar.NAMES[provider]}."
    elif mode == "doble":
        if not all(ready.values()):
            return None, "El chat doble necesita las dos API keys: la de Anthropic y la de OpenAI."
        if req["pair"] not in modelos.PAIRS:
            return None, "Elige una pareja de modelos."
    elif mode != "auto":
        return None, "Modo no válido."
    return req, None


@app.route("/chat", methods=["POST"])
def chat():
    data, active = body(), clients()
    req, problem = _check_request(data, {p: c is not None for p, c in active.items()})
    if problem:
        return {"error": problem}, 400

    cid, merge = data.get("conversation_id"), data.get("merge")
    text = str(data.get("text") or "").strip()
    if len(text) > MAX_TEXT:
        return {"error": "El mensaje es demasiado largo. Adjúntalo como archivo .txt."}, 400
    ids = data.get("files") if isinstance(data.get("files"), list) else []
    files = [almacen.file_meta(i) for i in ids[:MAX_FILES]]
    if any(f is None or f["kind"] == "created" for f in files):
        return {"error": "Uno de los adjuntos ya no existe. Vuelve a adjuntarlo."}, 400
    if merge is not None:
        if (not isinstance(merge, list) or len(merge) != 2 or merge[0] == merge[1]
                or not all(almacen.get(m) for m in merge)):
            return {"error": "Elige dos chats distintos."}, 400
        if req["mode"] != "manual":
            return {"error": "Elige qué modelo junta los dos chats."}, 400
        cid, files = None, []
        text = "Fusionar «{}» y «{}»".format(*(almacen.get(m)["title"] for m in merge))
    if not text and not files and not req["redo"]:
        return {"error": "Escribe un mensaje."}, 400

    current = config.settings()
    if cid is None:
        if req["redo"]:
            return {"error": "No hay ninguna respuesta que repetir."}, 400
        cid = almacen.create(text or files[0]["name"], current["default_cap"])
    conv = almacen.get(cid)
    if conv is None:
        return {"error": "Ese chat ya no existe."}, 404
    if req["redo"] and not conv["messages"]:
        return {"error": "No hay ninguna respuesta que repetir."}, 400

    # Gasto: el tope lo fijas tú y, además, la app te pide permiso cada cierta cantidad.
    if conv["spent"] >= conv["cap"]:
        return {"error": "Este chat ha llegado a su tope de gasto.", "needs": "cap",
                "spent": conv["spent"], "cap": conv["cap"]}, 402
    if current["warn_step"] and conv["spent"] - conv["acked"] >= current["warn_step"]:
        if data.get("ack") is not True:
            return {"error": "Aviso de gasto.", "needs": "ack", "spent": conv["spent"], "cap": conv["cap"]}, 402
        almacen.update(cid, lambda c: c.update(acked=c["spent"]))

    message = None
    if not req["redo"]:
        message = {"id": uuid.uuid4().hex, "role": "user", "text": text,
                   "files": [{k: f[k] for k in ("id", "name", "kind", "tokens")} for f in files]}
        if merge:
            message["merge"] = merge
    return _launch(cid, active, req, message)


def _release(cid: str) -> None:
    with _lock:
        _jobs.pop(cid, None)


def _launch(cid: str, active: dict, req: dict, message: dict | None):
    with _lock:
        if cid in _jobs:
            return {"error": "Este chat ya está respondiendo. Espera o detenlo."}, 409
        _jobs[cid] = None                         # reservado antes de tocar la conversación
    try:
        if message:
            almacen.update(cid, lambda c: c["messages"].append(message))
        job = conversar.start(cid, active, req, error_text, lambda: _release(cid))
    except BaseException:
        _release(cid)
        raise
    with _lock:
        if cid in _jobs:
            _jobs[cid] = job
    return _relay(job, {"type": "start", "conversation_id": cid, "title": almacen.get(cid)["title"], "message": message})


def _relay(job, first: dict) -> Response:
    """Pasa los eventos al navegador, con una señal cada 15 s para que no corte la conexión."""
    def generate():
        yield f"data: {json.dumps(first, ensure_ascii=False)}\n\n"
        while True:
            try:
                event = job.events.get(timeout=15)
            except queue.Empty:
                yield ": sigo aqui\n\n"
                continue
            if event is None:
                return
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
    return Response(generate(), mimetype="text/event-stream", headers={"X-Accel-Buffering": "no"})


@app.route("/compress/<cid>", methods=["POST"])
def compress(cid):
    active, conv = clients(), almacen.get(cid)
    if conv is None:
        return {"error": "Ese chat ya no existe."}, 404
    if not any(active.values()):
        return {"error": "Añade una API key en Ajustes para empezar."}, 400
    return _launch(cid, active, {"compress": True}, None)


@app.route("/stop/<cid>", methods=["POST"])
def stop(cid):
    job = _jobs.get(cid)
    if job is None:
        return {"error": "Este chat no está respondiendo."}, 404
    job.cancel.set()
    return {"ok": True}


# ── Memoria ───────────────────────────────────────────────────────────────────

@app.route("/memory", methods=["GET", "POST", "DELETE"])
def memory():
    if request.method == "POST":
        if not almacen.memory_add([body().get("text")], pending=False):
            return {"error": "No se ha guardado: está vacío, repetido o parece una clave o un número de tarjeta."}, 400
    elif request.method == "DELETE":
        almacen.memory_delete(None)
    return almacen.memory()


@app.route("/memory/<mid>", methods=["POST", "PATCH", "DELETE"])
def memory_item(mid):
    """POST acepta una propuesta, PATCH la corrige y DELETE la borra o la descarta."""
    if request.method == "DELETE":
        almacen.memory_delete(mid)
    elif request.method == "PATCH":
        if not almacen.memory_edit(mid, body().get("text")):
            return {"error": "No se ha cambiado: está vacío o parece una clave o un número de tarjeta."}, 400
    elif not almacen.memory_accept(mid):
        return {"error": "Esa propuesta ya no existe o la memoria está llena (100 recuerdos)."}, 400
    return almacen.memory()


# ── Arranque ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    for out in (sys.stdout, sys.stderr):   # la consola de Windows falla con algunos caracteres
        try:
            out.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    logging.basicConfig(level=logging.WARNING)
    almacen.clean_orphans()
    print(f"\n  NeoChat  ->  http://127.0.0.1:{PORT}\n  Ctrl+C para cerrarlo\n")
    app.run(host="127.0.0.1", port=PORT, threaded=True)
