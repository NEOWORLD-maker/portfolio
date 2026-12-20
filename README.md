<p align="center">
  <img src="assets/banner.svg" alt="Portfolio — AI projects, Claude Skills and automations" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-A78BFA?style=flat-square" alt="License: MIT"></a>
  <a href="https://github.com/NEOWORLD-maker/portfolio/actions/workflows/secret-scan.yml"><img src="https://img.shields.io/github/actions/workflow/status/NEOWORLD-maker/portfolio/secret-scan.yml?branch=main&label=security%20scan&style=flat-square" alt="Security scan"></a>
  <img src="https://img.shields.io/badge/secrets-0-22C55E?style=flat-square" alt="No secrets">
  <img src="https://img.shields.io/badge/powered%20by-Claude-D97757?style=flat-square&logo=anthropic&logoColor=white" alt="Powered by Claude">
</p>

<p align="center">
  <b>🇬🇧 English</b> · <a href="#-español">🇪🇸 Español</a>
</p>

---

## ✨ About

A growing collection of **AI projects, Claude Skills and automations** built to solve real business problems, each one documented with what it does, how to run it and the results it delivers.

## 🗂️ What's inside

| Folder | Content | Status |
|---|---|---|
| 🚀 [`proyectos/`](proyectos/) | Complete projects: AI agents, apps and games | ✅ 2 projects |
| 🧩 [`skills/`](skills/) | Reusable Claude Skills for business tasks, by department | ✅ 38 skills |
| 🧮 [`herramientas/`](herramientas/) | Offline browser tools that some skills recommend | ✅ 6 tools |
| 📚 [`docs/`](docs/) | Guides and documentation | 🚧 Coming soon |

## 🚀 Projects

| Project | What it does | Tech |
|---|---|---|
| 🏢 [**NeoEnterprise**](proyectos/neoenterprise/) | AI business consultant with Claude and GPT tabs: validates ideas, finds public funding and generates business plans, financial models and pitch decks | Claude Managed Agents · OpenAI Responses API · Flask |
| 💬 [**NeoChat**](proyectos/neochat/) | One chat for Claude and GPT: picks the best model for each message, or asks both and merges their answers. Local memory, context compression and spending limits | Claude Messages API · OpenAI Responses API · Flask |

## 🔐 Security first

This repository is built so that **nothing private can be published by mistake**:

| Layer | What it does |
|---|---|
| 🚫 `.gitignore` | Keys, `.env` files, agent memory and personal data never get uploaded |
| 🛑 Pre-commit check | Blocks any commit that contains keys, passwords, IP addresses, personal paths or emails |
| 🔎 Automatic scan | Every change is scanned with [Gitleaks](https://github.com/gitleaks/gitleaks), plus a **weekly** review |
| 🛡️ GitHub protection | Secret scanning and push protection are enabled |
| 🔄 Dependabot | Weekly security updates for the tools used |
| 💬 PR text check | PR titles, descriptions, reviews and comments are scanned too |
| 🤝 Rules for AI agents | Claude and GPT follow [AGENTS.md](AGENTS.md): no private data, only the owner merges |

More details in [SECURITY.md](SECURITY.md).

## 📄 License

Created by [NEOWORLD-maker](https://github.com/NEOWORLD-maker) and released under the [MIT License](LICENSE): free to use, modify and share, as long as you **keep the copyright notice**.

---

## 🇪🇸 Español

Colección en crecimiento de **proyectos de IA, Claude Skills y automatizaciones** creados para resolver problemas reales de negocio. Cada uno incluye qué hace, cómo usarlo y qué resultados consigue.

| Carpeta | Contenido | Estado |
|---|---|---|
| 🚀 [`proyectos/`](proyectos/) | Proyectos completos: agentes de IA, apps y juegos | ✅ 2 proyectos: [NeoEnterprise](proyectos/neoenterprise/) y [NeoChat](proyectos/neochat/) |
| 🧩 [`skills/`](skills/) | Claude Skills reutilizables para tareas de empresa, por departamento | ✅ 38 skills |
| 🧮 [`herramientas/`](herramientas/) | Herramientas de navegador, sin conexión, que recomiendan algunas skills | ✅ 6 herramientas |
| 📚 [`docs/`](docs/) | Guías y documentación | 🚧 Próximamente |

**Seguridad:** este repositorio está diseñado para que no se pueda publicar nada privado por error (claves, contraseñas, IP, rutas personales ni correos). Más información en [SECURITY.md](SECURITY.md).

**Colaboración:** Claude y GPT trabajan aquí con reglas estrictas ([AGENTS.md](AGENTS.md) y [CONTRIBUTING.md](CONTRIBUTING.md)): nada privado en código ni comentarios, sus revisiones son sugerencias y solo el propietario fusiona.

**Autoría y licencia:** creado por [NEOWORLD-maker](https://github.com/NEOWORLD-maker), con licencia [MIT](LICENSE). Puedes usarlo, modificarlo y compartirlo **conservando el aviso de autoría**.

---

<p align="center">
  Made by <a href="https://github.com/NEOWORLD-maker">NEOWORLD-maker</a>
</p>
