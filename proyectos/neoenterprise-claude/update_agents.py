# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
update_agents.py — Aplica a tus agentes los cambios de agents.py
(prompt, modelos, herramientas o skills). Crea una versión nueva de cada agente.

  python update_agents.py
"""

import anthropic

import agents
import config


def main():
    key = config.get_api_key()
    client = anthropic.Anthropic(api_key=key)
    ids = agents.sync(client)
    print(f"\nAgentes actualizados: Opus v{ids['opus']['agent_version']}, "
          f"Sonnet v{ids['sonnet']['agent_version']}")
    print("Reinicia server.py para usar las versiones nuevas.")


if __name__ == "__main__":
    main()
