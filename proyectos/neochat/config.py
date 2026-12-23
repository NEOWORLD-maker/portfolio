# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
config.py: rutas, API keys y ajustes de NeoChat.

Las keys se guardan en .env y todo lo demás en la carpeta datos/. Las dos cosas están en
.gitignore: nunca se suben al repositorio.
"""

import json
import os
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(BASE_DIR, ".env")
DATA_DIR = os.environ.get("NEOCHAT_DATOS") or os.path.join(BASE_DIR, "datos")

DEMO = None      # demo.py pone aquí sus mensajes de ejemplo

PROVIDERS = {"claude": ("ANTHROPIC_API_KEY", "sk-ant-", "Anthropic"),
             "gpt": ("OPENAI_API_KEY", "sk-", "OpenAI")}

# Ajuste: (valor por defecto, mínimo, máximo)
NUMBERS = {
    "compress_at": (30_000, 8_000, 800_000),    # tokens a partir de los que se comprime
    "max_context": (100_000, 8_000, 800_000),   # máximo que se envía en un mensaje, en tokens
    "warn_step": (5.0, 0.0, 1000.0),            # pide permiso cada X $ (0 = no pedir)
    "default_cap": (3.0, 0.05, 1000.0),         # tope de un chat nuevo, en $
}
CHOICES = {
    "memory_mode": ("preguntar", "automatica", "apagada"),
    "next_synth": ("claude", "gpt"),            # a quién le toca sintetizar en el chat doble
}
_lock = threading.RLock()


# ── API keys ──────────────────────────────────────────────────────────────────

def _read_env() -> dict:
    values = {}
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, encoding="utf-8") as f:
            for line in f:
                name, sep, value = line.strip().partition("=")
                if sep and not name.startswith("#"):
                    values[name.strip()] = value.strip().strip("\"'")
    return values


def validate_key(provider: str, key: str) -> str | None:
    """None si la key parece válida, o un mensaje que se entiende."""
    _, prefix, name = PROVIDERS[provider]
    if not key.isascii() or any(c.isspace() for c in key):
        return f"La key de {name} contiene espacios o caracteres raros. Cópiala de nuevo."
    if not key.startswith(prefix) or len(key) < 20:
        return f"La key de {name} debe empezar por «{prefix}» y estar completa."
    if provider == "gpt" and key.startswith("sk-ant-"):
        return "Esa key es de Anthropic: pégala en el campo de Claude."
    return None


def load_key(provider: str) -> str | None:
    var = PROVIDERS[provider][0]
    key = _read_env().get(var) or os.environ.get(var) or ""
    return key if key and validate_key(provider, key) is None else None


def save_key(provider: str, key: str) -> None:
    var = PROVIDERS[provider][0]
    with _lock:
        lines = []
        if os.path.exists(ENV_FILE):
            with open(ENV_FILE, encoding="utf-8") as f:
                lines = [l.rstrip("\n") for l in f if l.split("=", 1)[0].strip() != var]
        lines.append(f"{var}={key}")
        write_atomic(ENV_FILE, "\n".join(lines) + "\n")


# ── Archivos ──────────────────────────────────────────────────────────────────

def write_atomic(path: str, data) -> None:
    """Escribe en un temporal y lo cambia de golpe: nunca queda un archivo a medias."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{threading.get_ident()}.tmp"
    binary = isinstance(data, bytes)
    with open(tmp, "wb" if binary else "w", encoding=None if binary else "utf-8") as f:
        f.write(data)
    try:
        os.chmod(tmp, 0o600)   # solo tu usuario puede leerlo (en Windows no tiene efecto)
    except OSError:
        pass
    os.replace(tmp, path)


def read_json(path: str, default):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, type(default)) else default
    except (OSError, ValueError):
        return default


def write_json(path: str, data) -> None:
    write_atomic(path, json.dumps(data, ensure_ascii=False, indent=1))


# ── Ajustes ───────────────────────────────────────────────────────────────────

def _settings_file() -> str:
    return os.path.join(DATA_DIR, "ajustes.json")


def number(value, low: float, high: float) -> float | None:
    """El número si es válido y está en rango; si no, None."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        return None
    return float(value)


def settings() -> dict:
    saved = read_json(_settings_file(), {})
    out = {}
    for name, (default, low, high) in NUMBERS.items():
        value = number(saved.get(name), low, high)
        out[name] = default if value is None else value
    for name, options in CHOICES.items():
        out[name] = saved.get(name) if saved.get(name) in options else options[0]
    out["max_context"] = int(out["max_context"])
    out["compress_at"] = min(int(out["compress_at"]), out["max_context"])
    return out


def save_settings(changes: dict) -> str | None:
    """Guarda los ajustes válidos. Devuelve un mensaje si alguno no lo es."""
    with _lock:
        current = settings()
        for name, value in changes.items():
            if name in NUMBERS:
                _, low, high = NUMBERS[name]
                value = number(value, low, high)
                if value is None:
                    return f"El valor debe estar entre {low:g} y {high:g}."
            elif name not in CHOICES or value not in CHOICES[name]:
                return "Ajuste no válido."
            current[name] = value
        write_json(_settings_file(), current)
    return None
