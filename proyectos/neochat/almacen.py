# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
almacen.py: tus chats, tus archivos y tu memoria, solo en tu ordenador (carpeta datos/).

  datos/chats/<id>.json      un archivo por conversación
  datos/archivos/<id>.*      lo que adjuntas y lo que crean los modelos
  datos/memoria.json         lo que la app recuerda de ti
"""

import os
import re
import threading
import time
import uuid

import config

ID = re.compile(r"[0-9a-f]{32}")
DEFAULT_TITLE = "Chat nuevo"
MAX_MEMORY, MAX_PENDING, MEMORY_CHARS = 100, 20, 300
_lock = threading.RLock()

# Lo que nunca debe acabar en la memoria, aunque un modelo lo proponga.
_PRIVATE = re.compile(r"sk-[\w-]{8,}|\b(?:\d[ -]?){13,19}\b|\b[A-Z]{2}\d{2}(?: ?[\dA-Z]{4}){3,}"
                      r"|contrase(?:ñ|n)a|password|\bpin\b|\bcvv\b|api.?key|\btoken\b", re.I)


def _path(*parts) -> str:
    return os.path.join(config.DATA_DIR, *parts)


def valid_id(value) -> bool:
    return isinstance(value, str) and bool(ID.fullmatch(value))


# ── Conversaciones ────────────────────────────────────────────────────────────

def _chat(cid: str) -> str:
    return _path("chats", cid + ".json")


def create(title: str, cap: float) -> str:
    cid, now = uuid.uuid4().hex, time.time()
    config.write_json(_chat(cid), {
        "id": cid, "title": " ".join(title.split())[:60] or DEFAULT_TITLE, "created": now, "updated": now,
        "spent": 0.0, "acked": 0.0, "cap": cap, "summary": None, "messages": []})
    return cid


def get(cid) -> dict | None:
    if not valid_id(cid):
        return None
    with _lock:
        return config.read_json(_chat(cid), {}) or None


def update(cid: str, change) -> dict | None:
    """Lee, aplica change(conversación) y guarda, sin que otra petición se cruce."""
    with _lock:
        conv = get(cid)
        if conv is None:
            return None
        change(conv)
        conv["updated"] = time.time()
        config.write_json(_chat(cid), conv)
        return conv


def all_chats() -> list:
    folder = _path("chats")
    names = os.listdir(folder) if os.path.isdir(folder) else []
    chats = [get(n[:-5]) for n in names if n.endswith(".json")]
    return sorted((c for c in chats if c), key=lambda c: c["updated"], reverse=True)


def summaries() -> list:
    return [{"id": c["id"], "title": c["title"], "updated": c["updated"], "messages": len(c["messages"])}
            for c in all_chats()]


def _file_ids(conv: dict) -> set:
    return {f["id"] for m in conv["messages"] for version in [m, *m.get("previous", [])]
            for f in version.get("files", [])}


def delete(cid: str) -> bool:
    with _lock:
        conv = get(cid)
        if conv is None:
            return False
        for fid in _file_ids(conv):
            _remove_file(fid)
        os.remove(_chat(cid))
        return True


# ── Archivos ──────────────────────────────────────────────────────────────────

def save_file(name: str, mime: str, kind: str, data: bytes, tokens: int = 0) -> dict:
    fid = uuid.uuid4().hex
    meta = {"id": fid, "name": name, "mime": mime, "kind": kind, "tokens": tokens, "size": len(data)}
    config.write_atomic(_path("archivos", fid + ".bin"), data)
    config.write_json(_path("archivos", fid + ".json"), meta)
    return meta


def file_meta(fid) -> dict | None:
    return (config.read_json(_path("archivos", fid + ".json"), {}) or None) if valid_id(fid) else None


def file_data(fid: str) -> bytes | None:
    try:
        with open(_path("archivos", fid + ".bin"), "rb") as f:
            return f.read()
    except OSError:
        return None


def _remove_file(fid: str) -> None:
    for ext in (".bin", ".json"):
        try:
            os.remove(_path("archivos", fid + ext))
        except OSError:
            pass


def clean_orphans() -> None:
    """Al arrancar, borra los adjuntos subidos hace más de un día que no llegaste a enviar."""
    folder = _path("archivos")
    if not os.path.isdir(folder):
        return
    used = set().union(*(_file_ids(c) for c in all_chats()))
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if name.split(".")[0] not in used and os.path.getmtime(path) < time.time() - 86400:
            os.remove(path)


# ── Memoria ───────────────────────────────────────────────────────────────────

def memory() -> dict:
    with _lock:
        data = config.read_json(_path("memoria.json"), {})
        return {"items": data.get("items", []), "pending": data.get("pending", [])}


def _save_memory(data: dict) -> None:
    config.write_json(_path("memoria.json"), data)


def _clean(text) -> str:
    return " ".join(str(text or "").split())[:MEMORY_CHARS]


def is_secret(text: str) -> bool:
    return bool(_PRIVATE.search(text))


def memory_add(texts: list, pending: bool) -> list:
    """Añade recuerdos (o propuestas). Descarta repetidos y lo que parezca un secreto."""
    with _lock:
        data = memory()
        known = {i["text"].lower() for i in data["items"] + data["pending"]}
        target, limit = (data["pending"], MAX_PENDING) if pending else (data["items"], MAX_MEMORY)
        added = []
        for text in map(_clean, texts):
            if text and text.lower() not in known and not is_secret(text) and len(target) < limit:
                known.add(text.lower())
                added.append({"id": uuid.uuid4().hex, "text": text, "created": time.time()})
                target.append(added[-1])
        if added:
            _save_memory(data)
        return added


def memory_accept(mid: str) -> bool:
    with _lock:
        data = memory()
        item = next((i for i in data["pending"] if i["id"] == mid), None)
        if item is None or len(data["items"]) >= MAX_MEMORY:
            return False
        data["pending"].remove(item)
        data["items"].append(item)
        _save_memory(data)
        return True


def memory_edit(mid: str, text) -> bool:
    text = _clean(text)
    if not text or is_secret(text):
        return False
    with _lock:
        data = memory()
        for item in data["items"] + data["pending"]:
            if item["id"] == mid:
                item["text"] = text
                _save_memory(data)
                return True
    return False


def memory_delete(mid: str | None) -> None:
    """Borra un recuerdo, o todos si mid es None."""
    with _lock:
        _save_memory({key: [i for i in items if mid is not None and i["id"] != mid]
                      for key, items in memory().items()})
