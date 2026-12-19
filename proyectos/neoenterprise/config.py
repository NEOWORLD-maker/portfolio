# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
config.py — Carga, valida y guarda las API keys (Anthropic y, opcionalmente, OpenAI).

Orden de búsqueda:
  1. Archivo .env en la carpeta del proyecto  (lo crea la propia web al pegar la key)
  2. Variable de entorno ANTHROPIC_API_KEY

La key nunca sale de tu ordenador salvo hacia la API de Anthropic, y el
archivo .env está excluido de git (.gitignore).
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(BASE_DIR, ".env")
IDS_FILE = os.path.join(BASE_DIR, "neoenterprise_ids.json")
MEMORIA_FILE = os.path.join(BASE_DIR, "memoria.json")
CONVERSACIONES_FILE = os.path.join(BASE_DIR, "conversaciones.json")


def _read_env_file() -> dict:
    """Parser mínimo de .env, sin dependencias externas."""
    if not os.path.exists(ENV_FILE):
        return {}
    values = {}
    with open(ENV_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def read_setting(name: str, default: str) -> str:
    """Ajustes opcionales: primero .env, luego variables de entorno."""
    return _read_env_file().get(name) or os.environ.get(name) or default


def validate_key(key: str) -> str | None:
    """Devuelve None si la key parece válida, o un mensaje de error legible."""
    if not key:
        return "Falta la API key."
    if not key.isascii() or any(c.isspace() for c in key):
        return "La key contiene espacios o caracteres raros. Cópiala de nuevo desde la consola de Anthropic."
    if not key.startswith("sk-ant-"):
        return "La key debe empezar por 'sk-ant-'."
    if len(key) < 40:
        return "La key parece incompleta."
    return None


def load_api_key() -> str | None:
    """Devuelve la key guardada si es válida; None si no hay ninguna utilizable."""
    key = _read_env_file().get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    if key and validate_key(key) is None:
        return key
    return None


def save_setting(name: str, value: str) -> None:
    """Escribe NAME=value en .env conservando el resto de variables."""
    lines = []
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, encoding="utf-8") as f:
            lines = [l.rstrip("\n") for l in f if l.split("=", 1)[0].strip() != name]
    lines.append(f"{name}={value}")
    with open(ENV_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    try:
        os.chmod(ENV_FILE, 0o600)  # solo tu usuario puede leerlo (en Windows no tiene efecto)
    except OSError:
        pass


def save_api_key(key: str) -> None:
    save_setting("ANTHROPIC_API_KEY", key)


def get_api_key() -> str:
    """Para los scripts de terminal: devuelve la key o termina con un mensaje claro."""
    key = load_api_key()
    if key:
        return key
    print("\n" + "=" * 60, file=sys.stderr)
    print("  FALTA LA API KEY", file=sys.stderr)
    print("=" * 60, file=sys.stderr)
    print("  Opción fácil: arranca  python server.py  y pégala en la web.", file=sys.stderr)
    print(f"  Opción manual: crea {ENV_FILE}", file=sys.stderr)
    print("  con la línea  ANTHROPIC_API_KEY=tu-clave-aqui", file=sys.stderr)
    print("=" * 60 + "\n", file=sys.stderr)
    raise SystemExit(1)
