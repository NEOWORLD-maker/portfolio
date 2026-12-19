# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
comprobar_gpt.py — Prueba real del chat de GPT con tu propia key de OpenAI.

Uso:
  python comprobar_gpt.py

Usa exactamente el mismo código que la web (gpt_agent.py): comprueba la key y los
modelos, pide a GPT que cree un archivo pequeño con su intérprete de código y lo
descarga. Cuesta unos céntimos (un contenedor de 0,03 $ y una respuesta corta, menos de 0,10 $) y te
pide confirmación antes de gastar nada.
"""

import os
import sys
import tempfile

import config
import gpt_agent


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    if not gpt_agent.available():
        print("❌ Falta la librería de OpenAI. Ejecuta:  pip install -r requirements.txt")
        return 1
    key = config.read_setting("OPENAI_API_KEY", "")
    problem = gpt_agent.validate_key(key)
    if problem:
        print(f"❌ {problem} Pégala en la web (pestaña GPT) o en el archivo .env.")
        return 1

    client = gpt_agent.make_client(key)
    print("1/4 Comprobando la key…", end=" ", flush=True)
    try:
        gpt_agent.check_key(client)
    except Exception as exc:
        print(f"❌ {type(exc).__name__}: {getattr(exc, 'message', exc)}")
        return 1
    print("✅")

    print("2/4 Comprobando los modelos configurados…")
    for tier, model in gpt_agent.models().items():
        try:
            client.models.retrieve(model)
            print(f"    ✅ {model}")
        except Exception as exc:
            var = "OPENAI_MODEL_COMPLEX" if tier == "opus" else "OPENAI_MODEL_FAST"
            print(f"    ❌ {model}: {getattr(exc, 'message', exc)}")
            print(f"       Pon un modelo disponible en tu cuenta con {var}=... en el .env")
            return 1

    answer = input("3/4 La prueba real cuesta unos céntimos (menos de 0,10 $) en tu cuenta de OpenAI. ¿Continuar? [s/N] ")
    if answer.strip().lower() not in ("s", "si", "sí", "y", "yes"):
        print("Cancelado. No se ha gastado nada.")
        return 0

    sid = gpt_agent.new_session(client, "sonnet")   # el modelo rápido: más barato
    prompt = ("Prueba técnica: usa la herramienta de código para crear el archivo "
              "/mnt/data/prueba_neoenterprise.csv con una cabecera y 3 filas de ejemplo. "
              "No busques en internet. Responde solo con una frase.")
    text, tools = "", []
    for ev in gpt_agent.stream_chat(client, sid, prompt, [], budget_usd=1.0):
        if ev["type"] == "text":
            text += ev["text"]
        elif ev["type"] == "tool_use":
            tools.append(ev["name"])
        elif ev["type"] == "error":
            print(f"    ❌ {ev['message']}")
            return 1
    print(f"    Respuesta: {text.strip()[:200]}")
    print(f"    Herramientas usadas: {', '.join(tools) or 'ninguna'}")

    print("4/4 Descargando el archivo generado…", end=" ", flush=True)
    files = [f for f in gpt_agent.list_files(client, sid) if f["name"].endswith(".csv")]
    if not files:
        print("❌ GPT no generó el archivo. Repite la prueba; si vuelve a fallar, revisa tu acceso al Code Interpreter.")
        return 1
    path = os.path.join(tempfile.mkdtemp(prefix="neoenterprise-"), files[0]["name"])
    gpt_agent.download(client, files[0]["id"], path)
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().strip().splitlines()
    print(f"✅ ({len(lines)} líneas)")
    print(f"\n✅ El chat de GPT funciona. Gasto estimado: {gpt_agent._sessions[sid]['spent']:.3f} $")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
