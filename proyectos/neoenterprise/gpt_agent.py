# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
gpt_agent.py — Motor alternativo de NeoEnterprise con la API de OpenAI (Responses API).

Ofrece lo mismo que el motor de Claude, con las herramientas de OpenAI:
  - web_search        → investigación en fuentes oficiales
  - code_interpreter  → genera Excel, Word, PowerPoint y PDF en un contenedor en la nube

Los modelos y precios se pueden cambiar en el .env (ver .env.example). Los
eventos que devuelve tienen el mismo formato que el motor de Claude, así la
web no necesita saber con qué motor habla.
"""

import threading
import uuid

import agents
import config

try:
    import openai
except ImportError:  # el motor GPT es opcional
    openai = None

# Modelos por defecto (según la documentación de OpenAI, diciembre de 2026).
MODEL_COMPLEX = config.read_setting("OPENAI_MODEL_COMPLEX", "gpt-6.3-astra")
MODEL_FAST = config.read_setting("OPENAI_MODEL_FAST", "gpt-6.2-sol")
EFFORT = {"opus": "high", "sonnet": "medium"}

from presupuesto import CONTAINER_COST, PRICES, WEB_SEARCH_COST, plan

# El prompt es el mismo; solo cambia dónde se guardan los documentos.
SYSTEM_PROMPT = agents.SYSTEM_PROMPT.replace("/mnt/session/uploads/", "/mnt/data/").replace(
    "/mnt/session/outputs/", "/mnt/data/") + (
    "\n\nPara crear documentos usa la herramienta de código (python-docx, openpyxl, python-pptx "
    "o reportlab) y guárdalos con un nombre descriptivo en /mnt/data/."
)

_sessions: dict[str, dict] = {}
_lock = threading.Lock()
_active = set()


def available() -> bool:
    return openai is not None


def validate_key(key: str) -> str | None:
    if not key:
        return "Falta la API key de OpenAI."
    if not key.isascii() or any(c.isspace() for c in key):
        return "La key contiene espacios o caracteres raros."
    if not key.startswith("sk-") or len(key) < 20:
        return "La key de OpenAI debe empezar por 'sk-'."
    return None


def make_client(key: str):
    return openai.OpenAI(api_key=key)


def check_key(client) -> None:
    client.models.list()  # comprobación gratuita


def models() -> dict:
    return {"opus": MODEL_COMPLEX, "sonnet": MODEL_FAST}


def new_session(client, tier: str) -> str:
    sid = "gpt_" + uuid.uuid4().hex
    with _lock:
        _sessions[sid] = {
            "model": models().get(tier, MODEL_COMPLEX),
            "effort": EFFORT.get(tier, "medium"),
            "previous_response_id": None,
            "container_id": None,
            "spent": 0.0,
        }
    return sid


def has_session(sid: str) -> bool:
    return sid in _sessions


def export_state(sid: str) -> dict | None:
    s = _sessions.get(sid)
    return dict(s) if s else None


def restore_session(sid: str, state) -> bool:
    """Recupera un chat guardado (tras reiniciar la app) para poder seguirlo."""
    if not isinstance(state, dict) or not is_gpt_session(sid):
        return False
    model = state.get("model")
    if model not in models().values() and model not in PRICES:
        return False
    with _lock:
        if sid in _sessions:
            return True
        _sessions[sid] = {
            "model": model,
            "effort": state.get("effort") if state.get("effort") in EFFORT.values() else "medium",
            "previous_response_id": state.get("previous_response_id") if isinstance(state.get("previous_response_id"), str) else None,
            "container_id": state.get("container_id") if isinstance(state.get("container_id"), str) else None,
            "context_tokens": int(state.get("context_tokens") or 0),
            "spent": float(state.get("spent") or 0),
        }
    return True


def is_gpt_session(sid: str) -> bool:
    return sid.startswith("gpt_")


def _existing_container(client, s: dict) -> str | None:
    """Reutiliza el contenedor de la conversación; si caducó (20 min sin uso), crea otro."""
    cid = s["container_id"]
    if cid:
        try:
            if client.containers.retrieve(cid).status != "expired":
                return cid
        except Exception:
            pass
    return None


def _create_container(client, s: dict) -> str:
    # Sin internet: el código que escribe GPT no puede enviar tus datos a ningún sitio.
    # Caduca a los 20 min sin uso (mínimo de OpenAI), así no queda nada guardado.
    cid = client.containers.create(
        name="neoenterprise", memory_limit="1g",
        network_policy={"type": "disabled"},
        expires_after={"anchor": "last_active_at", "minutes": 20},
    ).id
    s["container_id"] = cid
    s["spent"] += CONTAINER_COST
    return cid


def upload(client, filename, stream, mime) -> str:
    return client.files.create(file=(filename, stream, mime), purpose="user_data").id


# Tipos que el modelo puede leer directamente; el resto (p. ej. .md) solo va al contenedor.
MODEL_READABLE = (".pdf", ".docx", ".pptx", ".txt")  # Excel y CSV: el código los lee (más barato y exacto)


def _attach_to_container(client, cid: str, files: list) -> list:
    """Copia los documentos al contenedor para que el código pueda abrirlos (/mnt/data/)."""
    paths = []
    for fi in files:
        if fi.get("kind") != "image":
            f = client.containers.files.create(cid, file_id=fi["file_id"])
            paths.append(getattr(f, "path", None) or fi["filename"])
    return paths


def _content(message: str, files: list, paths: list) -> list:
    parts = []
    for fi in files:
        if fi.get("kind") == "image":
            parts.append({"type": "input_image", "file_id": fi["file_id"]})
        elif fi["filename"].lower().endswith(MODEL_READABLE):
            parts.append({"type": "input_file", "file_id": fi["file_id"]})
    if paths:
        parts.append({"type": "input_text", "text": "Archivos adjuntos disponibles para el código: " + ", ".join(paths)})
    if message:
        parts.append({"type": "input_text", "text": message})
    return parts or [{"type": "input_text", "text": ""}]


def stream_chat(client, sid: str, message: str, files: list, budget_usd: float):
    """Genera eventos {'type': 'text'|'tool_use'|'done'|'error', ...} como el motor de Claude."""
    with _lock:
        busy = sid in _active
        if not busy:
            _active.add(sid)
    if busy:
        yield {"type": "error", "message": "Espera a que termine la respuesta anterior."}
        return
    terminal = None
    try:
        for event in _stream_chat(client, sid, message, files, budget_usd):
            if event["type"] in ("done", "error"):
                terminal = event
            else:
                yield event
    finally:
        with _lock:
            _active.discard(sid)
    if terminal:
        yield terminal


def _stream_chat(client, sid, message, files, budget_usd):
    s = _sessions.get(sid)
    if s is None:
        yield {"type": "error", "message": "La conversación ha caducado. Pulsa «+ Nueva conversación»."}
        return
    if budget_usd > 0 and s["spent"] >= budget_usd:
        yield {"type": "error", "message":
               f"Esta conversación ha llegado a su tope de gasto ({budget_usd:g} $). "
               "Abre una sesión nueva o sube NEOENTERPRISE_BUDGET_USD en el .env."}
        return

    cid = _existing_container(client, s)
    try:
        limits = plan(s, budget_usd, SYSTEM_PROMPT, message, files, cid is None)
    except ValueError as exc:
        yield {"type": "error", "message": str(exc)}
        return
    if cid is None:
        cid = _create_container(client, s)
    paths = _attach_to_container(client, cid, files)
    stream = client.responses.create(
        model=s["model"],
        instructions=SYSTEM_PROMPT,
        input=[{"role": "user", "content": _content(message, files, paths)}],
        # La primera vez no se envía (ni siquiera como null).
        **({"previous_response_id": s["previous_response_id"]} if s["previous_response_id"] else {}),
        tools=[
            {"type": "web_search"},
            {"type": "code_interpreter", "container": cid},
        ],
        reasoning={"effort": s["effort"]},
        max_output_tokens=limits.tokens,
        max_tool_calls=limits.calls,      # evita bucles de búsquedas que disparen el gasto
        prompt_cache_key="neoenterprise",   # reutiliza la caché del prompt: más barato y rápido
        stream=True,
    )

    chars, usage = 0, None
    try:
        for event in stream:
            etype = event.type
            if etype == "response.output_text.delta":
                chars += len(event.delta)
                yield {"type": "text", "text": event.delta}
            elif etype == "response.output_item.done":
                item = event.item
                if item.type == "web_search_call":
                    s["spent"] += WEB_SEARCH_COST
                    query = getattr(getattr(item, "action", None), "query", "") or ""
                    yield {"type": "tool_use", "name": "web_search", "input": {"query": query}}
                elif item.type == "code_interpreter_call":
                    yield {"type": "tool_use", "name": "bash", "input": {}}
            elif etype in ("response.completed", "response.incomplete"):
                resp = event.response
                s["previous_response_id"] = resp.id
                usage = resp.usage
                s["context_tokens"] = (usage.input_tokens + usage.output_tokens if usage else
                                       limits.estimated_input + (chars + 2) // 3)
                if etype == "response.incomplete":
                    yield {"type": "text", "text": "\n\n*(Respuesta cortada por longitud. Pídeme que continúe.)*"}
                yield {"type": "done"}
                return
            elif etype == "response.failed":
                usage = getattr(event.response, "usage", None)
                err = getattr(event.response, "error", None)
                yield {"type": "error", "message": getattr(err, "message", None) or "OpenAI no pudo completar la respuesta."}
                return
            elif etype == "error":
                yield {"type": "error", "message": event.message}
                return
        yield {"type": "error", "message": "La conexión con OpenAI se cortó antes de terminar. Vuelve a intentarlo."}
    finally:
        if usage is not None:
            _charge(s, usage)
        else:
            price_in, price_out = PRICES.get(s["model"], PRICES["gpt-6.3-astra"])
            s["spent"] += (limits.estimated_input * price_in + ((chars + 2) // 3) * price_out) / 1_000_000
        if hasattr(stream, "close"):
            stream.close()


def _charge(s: dict, usage) -> None:
    if not usage:
        return
    price_in, price_out = PRICES.get(s["model"], PRICES["gpt-6.3-astra"])
    s["spent"] += (usage.input_tokens * price_in + usage.output_tokens * price_out) / 1_000_000


def list_files(client, sid: str) -> list:
    s = _sessions.get(sid)
    if not s or not s["container_id"]:
        return []
    files = client.containers.files.list(container_id=s["container_id"])
    out = []
    for f in files.data:
        if f.source == "user":
            continue  # lo que subió el usuario no es un resultado
        name = (f.path or f.id).rsplit("/", 1)[-1]
        # El id lleva el contenedor para poder descargarlo sin más estado.
        out.append({"id": f"gpt~{s['container_id']}~{f.id}", "name": name})
    return out


def is_gpt_file(file_id: str) -> bool:
    return file_id.startswith("gpt~")


def download(client, file_id: str, path: str) -> None:
    _, container_id, fid = file_id.split("~", 2)
    content = client.containers.files.content.retrieve(fid, container_id=container_id)
    content.write_to_file(path)
