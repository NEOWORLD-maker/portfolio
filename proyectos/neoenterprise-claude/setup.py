# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
setup.py — Alternativa por terminal al asistente de la web.

No hace falta ejecutarlo: server.py crea los agentes solo la primera vez
que pegas tu API key. Úsalo si prefieres hacerlo sin navegador.

  python setup.py
"""

import anthropic

import agents
import config


def main():
    if agents.load_ids():
        print("Los agentes ya existen (neoenterprise_ids.json).")
        print("  - Para aplicar cambios del prompt o modelos:  python update_agents.py")
        print("  - Para arrancar la web:                        python server.py")
        return

    key = config.get_api_key()

    client = anthropic.Anthropic(api_key=key)
    ids = agents.provision(client)
    print("\nSetup completado:")
    print(f"  Entorno: {ids['environment_id']}")
    print(f"  Opus:    {ids['opus']['agent_id']}")
    print(f"  Sonnet:  {ids['sonnet']['agent_id']}")
    print("\nAhora ejecuta:  python server.py")


if __name__ == "__main__":
    main()
