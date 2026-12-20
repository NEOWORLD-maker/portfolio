# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
motor_gpt.py: habla con GPT (Responses API de OpenAI). Mismas funciones que motor_claude.py.

Todas las peticiones van con store=False: OpenAI no guarda la conversación para reutilizarla.
"""

import base64
import json

import openai

import contexto
import modelos

DOCS_NOTE = ("\n\nPara crear archivos usa la herramienta de código (python-docx, openpyxl, python-pptx o "
             "reportlab) y guárdalos en /mnt/data/ con un nombre descriptivo.")
MAX_FILE = 32 * 1024 * 1024


def make_client(key: str):
    return openai.OpenAI(api_key=key)


def check_key(client) -> None:
    client.models.list()   # gratis


def _input(turns: list) -> list:
    out = []
    for t in turns:
        if t["role"] == "assistant":
            if t["text"].strip():
                out.append({"role": "assistant", "content": t["text"]})
            continue
        parts = []
        for f in t.get("files", []):
            if f["kind"] == "text":
                parts.append({"type": "input_text", "text": f["text"]})
                continue
            url = f"data:{f['mime']};base64," + base64.b64encode(f["data"]).decode()
            parts.append({"type": "input_image", "image_url": url} if f["kind"] == "image"
                         else {"type": "input_file", "filename": f["name"], "file_data": url})
        if t["text"].strip():
            parts.append({"type": "input_text", "text": t["text"]})
        if t.get("recall"):
            parts.append({"type": "input_text", "text": t["recall"]})
        if parts:
            out.append({"role": "user", "content": parts})
    return out


def _cost(model: str, usage) -> float:
    # La entrada en caché se cuenta a precio completo: el cálculo tira a lo alto, nunca a lo bajo.
    return modelos.cost(model, usage.input_tokens, usage.output_tokens) if usage else 0.0


def _fetch_files(client, cid: str) -> list:
    out = []
    for f in client.containers.files.list(container_id=cid):
        if f.source != "user" and (f.bytes or 0) <= MAX_FILE:
            out.append(((f.path or f.id).rsplit("/", 1)[-1],
                        client.containers.files.content.retrieve(f.id, container_id=cid).read()))
    return out


def stream(client, model, system, turns, *, web, docs, effort, max_tokens, max_cost, cancel, max_tool_calls=12):
    spent, stop, error, cid, files, sources = 0.0, "ok", None, None, [], {}
    chars, finished, s = 0, False, None
    try:
        tools = [{"type": "web_search"}] if web else []
        if docs:
            # Sin internet: el código que escribe GPT no puede mandar tus datos a ningún sitio.
            cid = client.containers.create(
                name="neochat", memory_limit="1g", network_policy={"type": "disabled"},
                expires_after={"anchor": "last_active_at", "minutes": 20}).id
            spent += modelos.CONTAINER_COST
            tools.append({"type": "code_interpreter", "container": cid})
        s = client.responses.create(
            model=model, instructions=system + (DOCS_NOTE if docs else ""), input=_input(turns),
            reasoning={"effort": effort}, max_output_tokens=max_tokens, store=False, stream=True,
            prompt_cache_key="neochat", **({"tools": tools, "max_tool_calls": max_tool_calls} if tools else {}))
        for ev in s:
            if ev.type == "response.output_item.done" and ev.item.type == "web_search_call":
                spent += modelos.SEARCH_COST
            if cancel.is_set() and ev.type not in ("response.completed", "response.incomplete", "response.failed"):
                stop = "cancel"
                break
            if ev.type in ("response.output_text.delta", "response.refusal.delta"):
                chars += len(ev.delta)
                yield {"type": "text", "text": ev.delta}
            elif ev.type == "response.output_item.added":
                label = {"web_search_call": "Buscando en internet",
                         "code_interpreter_call": "Creando el archivo"}.get(ev.item.type)
                if label:
                    yield {"type": "status", "text": label}
            elif ev.type == "response.output_item.done":
                if ev.item.type == "message":
                    for part in ev.item.content:
                        for a in getattr(part, "annotations", None) or []:
                            if a.type == "url_citation":
                                sources.setdefault(a.url, a.title or a.url)
            elif ev.type in ("response.completed", "response.incomplete"):
                finished = True
                spent += _cost(model, ev.response.usage)
                if cancel.is_set():
                    stop = "cancel"
                elif ev.type == "response.incomplete":
                    reason = getattr(ev.response.incomplete_details, "reason", "")
                    stop = "refusal" if reason == "content_filter" else "max"
                break
            elif ev.type == "response.failed":
                finished = bool(ev.response.usage)
                spent += _cost(model, ev.response.usage)
                raise RuntimeError(getattr(ev.response.error, "message", "") or "OpenAI no pudo completar la respuesta.")
            elif ev.type == "error":
                raise RuntimeError(ev.message)
        else:
            raise RuntimeError("La conexión con OpenAI se cortó antes de terminar.")
        if cid and stop != "cancel":
            files = _fetch_files(client, cid)
    except Exception as exc:
        stop, error = ("cancel", None) if cancel.is_set() else ("error", exc)
    finally:
        if s is not None:
            s.close()
        if cid:
            try:
                client.containers.delete(cid)   # ya tienes los archivos: no queda copia allí
            except openai.APIError:
                pass
    if not finished and s is not None:
        # Sin usage final solo podemos estimar el texto visible y la entrada enviada.
        size = contexto.estimate(system + (DOCS_NOTE if docs else "")) + contexto.turns_tokens(turns)
        spent += modelos.cost(model, size, (chars + 2) // 3)
    yield {"type": "end", "cost": spent, "model": model, "served": model, "stop": stop, "error": error,
           "files": files, "sources": [{"url": u, "title": t} for u, t in sources.items()]}


def ask_json(client, model, system, prompt, schema, prefix="") -> tuple[dict, float]:
    r = client.responses.create(
        model=model, instructions=system, input=prefix + prompt, max_output_tokens=3000, store=False,
        reasoning={"effort": "low"},
        text={"format": {"type": "json_schema", "name": "respuesta", "schema": schema, "strict": True}})
    return json.loads(r.output_text), _cost(model, r.usage)
