# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
motor_claude.py: habla con Claude (API de mensajes de Anthropic).

Igual que motor_gpt.py, ofrece dos funciones:
  stream()    respuesta en directo, con búsqueda web y creación de archivos opcionales
  ask_json()  pregunta interna corta con respuesta en JSON (elegir modelo, recordar)

stream() termina siempre con un evento "end" con el coste, también si hay un error.
"""

import base64
import json

import anthropic

import modelos

SKILLS = [{"type": "anthropic", "skill_id": s, "version": "latest"} for s in ("docx", "xlsx", "pptx", "pdf")]
MAX_FILE = 32 * 1024 * 1024
MAX_PAUSES = 6


def make_client(key: str):
    return anthropic.Anthropic(api_key=key)


def check_key(client) -> None:
    client.models.list(limit=1)   # gratis


def _messages(turns: list) -> list:
    out = []
    for t in turns:
        blocks = []
        for f in t.get("files", []):
            if f["kind"] == "text":
                blocks.append({"type": "text", "text": f["text"]})
                continue
            block = {"type": "image" if f["kind"] == "image" else "document",
                     "source": {"type": "base64", "media_type": f["mime"],
                                "data": base64.b64encode(f["data"]).decode()}}
            if f["kind"] == "pdf":
                block["title"] = f["name"][:200]
            blocks.append(block)
        if t["text"].strip():
            blocks.append({"type": "text", "text": t["text"]})
        if t.get("recall") and blocks:
            # La caché se guarda hasta aquí: lo recuperado cambia en cada mensaje y la estropearía.
            blocks[-1]["cache_control"] = {"type": "ephemeral"}
            blocks.append({"type": "text", "text": t["recall"]})
        if blocks:
            out.append({"role": t["role"], "content": blocks})
    return out


def _cost(model: str, usage) -> float:
    if not usage:
        return 0.0
    # Si otro modelo ha tenido que responder, cada intento se paga a su precio.
    attempts = [u for u in (getattr(usage, "iterations", None) or []) if getattr(u, "model", None)] or [usage]
    total = sum(modelos.cost(getattr(u, "model", None) or model, u.input_tokens or 0, u.output_tokens or 0,
                             u.cache_read_input_tokens or 0, u.cache_creation_input_tokens or 0)
                for u in attempts)
    tools = getattr(usage, "server_tool_use", None)
    return total + (getattr(tools, "web_search_requests", 0) or 0) * modelos.SEARCH_COST


def _collect(content, sources: dict, seen: dict, file_ids: list) -> None:
    """Saca de la respuesta las fuentes citadas, las páginas consultadas y los archivos creados."""
    for b in content:
        for c in getattr(b, "citations", None) or []:
            if getattr(c, "url", None):
                sources.setdefault(c.url, c.title or c.url)
        inner = getattr(b, "content", None)
        if b.type == "web_search_tool_result" and isinstance(inner, list):
            for r in inner:
                seen.setdefault(r.url, r.title or r.url)
        for item in getattr(inner, "content", None) or []:
            if getattr(item, "file_id", None):
                file_ids.append(item.file_id)


def _fetch_files(client, ids: list) -> list:
    """Trae los archivos a tu ordenador y los borra de los servidores de Anthropic."""
    out = []
    for fid in dict.fromkeys(ids):
        meta = client.files.retrieve_metadata(fid)
        if meta.size_bytes <= MAX_FILE:
            out.append((meta.filename, client.files.download(fid).read()))
        try:
            client.files.delete(fid)
        except anthropic.APIError:
            pass
    return out


def stream(client, model, system, turns, *, web, docs, effort, max_tokens, max_cost, cancel):
    tools = []
    if web:
        tools.append({"type": "web_search_20260318", "name": "web_search", "max_uses": 5})
    if docs:
        tools.append({"type": "code_execution_20260521", "name": "code_execution"})
    extra = {"tools": tools} if tools else {}
    if model != "claude-haiku-5-5":
        # Si un filtro de seguridad salta por error, Anthropic reintenta con otro modelo suyo.
        extra.update(fallbacks="default", betas=["server-side-fallback-2026-07-01"])

    if not any(t.get("recall") for t in turns):
        extra["cache_control"] = {"type": "ephemeral"}

    messages, container = _messages(turns), None
    spent, served, stop, error = 0.0, model, "ok", None
    sources, seen, file_ids, files = {}, {}, [], []
    chars = in_tokens = 0          # para estimar el coste si se corta a medias
    try:
        for _ in range(MAX_PAUSES):
            if docs:
                extra["container"] = {"skills": SKILLS, **({"id": container} if container else {})}
            chars = in_tokens = 0
            with client.beta.messages.stream(
                model=model, max_tokens=max_tokens, system=system, messages=messages,
                thinking={"type": "adaptive"}, output_config={"effort": effort},
                **extra,
            ) as s:
                for ev in s:
                    if cancel.is_set():
                        stop = "cancel"
                        break
                    if ev.type == "message_start":
                        u = ev.message.usage
                        in_tokens = u.input_tokens + (u.cache_read_input_tokens or 0) + (u.cache_creation_input_tokens or 0)
                    elif ev.type == "text":
                        chars += len(ev.text)
                        yield {"type": "text", "text": ev.text}
                    elif ev.type == "content_block_start" and ev.content_block.type == "server_tool_use":
                        yield {"type": "status", "text": "Buscando en internet"
                               if ev.content_block.name == "web_search" else "Trabajando en ello"
                               if not docs else "Creando el archivo"}
                if stop == "cancel":
                    break
                msg = s.get_final_message()
            spent += _cost(model, msg.usage)
            chars = in_tokens = 0
            served = msg.model
            _collect(msg.content, sources, seen, file_ids)
            if msg.stop_reason != "pause_turn":
                stop = {"refusal": "refusal", "max_tokens": "max",
                        "model_context_window_exceeded": "max"}.get(msg.stop_reason, "ok")
                break
            if spent >= max_cost:
                stop = "budget"
                break
            container = msg.container.id if msg.container else container
            messages = messages + [{"role": "assistant", "content": msg.content}]
        else:
            stop = "max"
        if file_ids:
            files = _fetch_files(client, file_ids)
    except Exception as exc:     # el error viaja en "end" para no perder lo ya escrito ni su coste
        stop, error = ("cancel", None) if cancel.is_set() else ("error", exc)
    spent += modelos.cost(model, in_tokens, chars // 3)
    if not sources:              # buscó, pero no citó: al menos se ve qué páginas miró
        sources = dict(list(seen.items())[:5])
    yield {"type": "end", "cost": spent, "model": served if served in modelos.MODELS else model,
           "served": served, "stop": stop, "error": error, "files": files,
           "sources": [{"url": u, "title": t} for u, t in sources.items()]}


def ask_json(client, model, system, prompt, schema, prefix="") -> tuple[dict, float]:
    """prefix: texto largo que se repite entre llamadas; se guarda en la caché."""
    content = [{"type": "text", "text": prompt}]
    if prefix:
        content.insert(0, {"type": "text", "text": prefix, "cache_control": {"type": "ephemeral"}})
    r = client.messages.create(
        model=model, max_tokens=3000, system=system,
        messages=[{"role": "user", "content": content}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}},
    )
    return json.loads("".join(b.text for b in r.content if b.type == "text")), _cost(model, r.usage)
