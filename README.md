<p align="center">
  <img src="assets/banner.svg" alt="Portfolio — AI projects, Claude Skills and automations" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-A78BFA?style=flat-square" alt="License: MIT"></a>
  <a href="https://github.com/NEOWORLD-maker/portfolio/actions/workflows/secret-scan.yml"><img src="https://img.shields.io/github/actions/workflow/status/NEOWORLD-maker/portfolio/secret-scan.yml?branch=main&label=security%20scan&style=flat-square" alt="Security scan"></a>
  <a href="https://github.com/NEOWORLD-maker/portfolio/actions/workflows/pruebas.yml"><img src="https://img.shields.io/github/actions/workflow/status/NEOWORLD-maker/portfolio/pruebas.yml?branch=main&label=tests&style=flat-square" alt="Tests"></a>
  <img src="https://img.shields.io/badge/powered%20by-Claude-D97757?style=flat-square&logo=anthropic&logoColor=white" alt="Powered by Claude">
</p>

<p align="center">
  <b>🇬🇧 English</b> · <a href="#-español">🇪🇸 Español</a>
</p>

---

## ✨ About

A growing collection of **AI projects, Claude Skills and automations** built to solve real business problems, with setup instructions and examples.

**Try a reproducible example without API keys.** Download [13-week cash flow](herramientas/tesoreria-13-semanas/index.html), open it locally, press **English** and select **Load example**. Starting with €28,000, the sample reaches €10,600 in week 8 and ends at €21,400. [Run the checks](docs/comprobaciones.md).

## Interactive demos · Demos interactivas

[Browse the catalog / Explorar catálogo](index.html) · [NeoRetail](proyectos/neoretail/index.html) · [Case studies / Casos prácticos](docs/casos/README.md) · [Skill results / Resultados de las skills](skills/evaluacion-resultados.md)

Download the repository and open `index.html` locally. Descarga el repositorio y abre `index.html` para buscar por departamento y probar las herramientas.

<p align="center">
  <a href="proyectos/neoretail/"><img src="proyectos/neoretail/captura.png" alt="NeoRetail: ventas, conversión y margen de tres tiendas ficticias durante seis meses" width="640"></a>
</p>

NeoEnterprise and NeoChat also have a demo mode with prepared answers: no keys, no cost. Tienen modo demo con respuestas preparadas, sin claves ni gasto.

| [NeoEnterprise](proyectos/neoenterprise/#-try-the-demo-no-keys-no-cost) | [NeoChat](proyectos/neochat/#-demo-mode-no-keys-no-cost) |
|:-:|:-:|
| ![NeoEnterprise en modo demo: plan de empresa de una compañía ficticia](proyectos/neoenterprise/capturas/plan-de-empresa.png) | ![NeoChat en modo demo: una respuesta que junta las de Claude y GPT](proyectos/neochat/capturas/demo-doble.png) |

## 🗂️ What's inside

| Folder | Content | Status |
|---|---|---|
| 🚀 [`proyectos/`](proyectos/) | Complete projects: AI agents, apps and games | ✅ 4 projects |
| 🧩 [`skills/`](skills/) | Reusable Claude Skills for business tasks, by department (in Spanish) | ✅ 38 skills |
| 🇬🇧 [`skills-en/`](skills-en/README.md) | Ten of those skills in English | ✅ 10 skills |
| 🧮 [`herramientas/`](herramientas/) | Offline browser tools that some skills recommend | ✅ 6 tools, English and Spanish, keyboard and mobile friendly |
| ⚙️ [`automatizaciones/`](automatizaciones/) | Make templates: lead response, incoming invoices, payment reminders and error alerts (guides in Spanish) | ✅ 4 templates |
| 📚 [`docs/`](docs/) | [Case studies](docs/casos/README.md): three fictional business problems, worked end to end (in Spanish) | ✅ 3 cases · [Run checks](docs/comprobaciones.md) |

## 🚀 Projects

| Project | What it does | Tech |
|---|---|---|
| [**NeoRetail**](proyectos/neoretail/) | Compare stores month by month, with charts and Excel or CSV files | Offline HTML · JavaScript |
| 🏢 [**NeoEnterprise**](proyectos/neoenterprise/) | AI business consultant with Claude and GPT tabs: validates ideas, finds public funding and generates business plans, financial models and pitch decks. [Try it without keys or cost](proyectos/neoenterprise/#-try-the-demo-no-keys-no-cost): `python demo.py` | Claude Managed Agents · OpenAI Responses API · Flask |
| 🏢 [**NeoEnterprise · Claude Edition**](proyectos/neoenterprise-claude/) | The Claude-only version, with live spend control | Claude Managed Agents · Flask |
| 💬 [**NeoChat**](proyectos/neochat/) | One chat for Claude and GPT: picks the best model for each message, or asks both and merges their answers. Local memory, context compression and spending limits. [Try it without keys](proyectos/neochat/#-demo-mode-no-keys-no-cost): `NeoChat-demo.bat` or `python demo.py` | Claude Messages API · OpenAI Responses API · Flask |

## Verification and security

Every pull request automatically runs the tests for the catalog, the tools, NeoChat, NeoEnterprise and the web pages.

5 of 38 skills measured: the minimum criterion is met in 15 of 15 answers with the skill and in 12 of 15 without it. The whole gap comes from one skill, and answers with a skill take longer. [See the results](skills/evaluacion-resultados.md).

[Run the checks](docs/comprobaciones.md) · [Security controls](SECURITY.md) · [Agent rules](AGENTS.md). Review staged changes before committing.

## 📄 License

Created by [NEOWORLD-maker](https://github.com/NEOWORLD-maker) and released under the [MIT License](LICENSE): free to use, modify and share, as long as you **keep the copyright notice**.

---

## 🇪🇸 Español

Colección en crecimiento de **proyectos de IA, Claude Skills y automatizaciones** creados para resolver problemas reales de negocio. Puedes empezar sin claves de API con el [ejemplo de tesorería](herramientas/tesoreria-13-semanas/index.html). Descarga el HTML, ábrelo y pulsa **Cargar ejemplo**. Con 28.000 € iniciales, la caja baja a 10.600 € en la semana 8 y termina en 21.400 €. [Consulta cómo comprobarlo](docs/comprobaciones.md).

| Carpeta | Contenido | Estado |
|---|---|---|
| 🚀 [`proyectos/`](proyectos/) | Proyectos completos: agentes de IA, apps y juegos | ✅ 4 proyectos (abajo) |
| 🧩 [`skills/`](skills/) | Claude Skills reutilizables para tareas de empresa, por departamento | ✅ 38 skills |
| 🇬🇧 [`skills-en/`](skills-en/README.md) | Diez de esas skills en inglés | ✅ 10 skills |
| 🧮 [`herramientas/`](herramientas/) | Herramientas de navegador, sin conexión, que recomiendan algunas skills | ✅ 6 herramientas, en español e inglés, con teclado y en móvil |
| ⚙️ [`automatizaciones/`](automatizaciones/) | Plantillas de Make: respuesta a contactos, facturas recibidas, cobros y aviso de errores | ✅ 4 plantillas |
| 📚 [`docs/`](docs/) | [Casos prácticos](docs/casos/README.md): tres problemas de empresas ficticias resueltos de principio a fin | ✅ 3 casos · [Comprobaciones](docs/comprobaciones.md) |

| Proyecto | Qué hace |
|---|---|
| [**NeoRetail**](proyectos/neoretail/) | Compara tiendas por meses, con gráficos y archivos de Excel o CSV |
| [**NeoEnterprise**](proyectos/neoenterprise/) | Consultor de empresa con Claude y GPT. [Pruébalo sin claves ni gasto](proyectos/neoenterprise/#-try-the-demo-no-keys-no-cost): `python demo.py` |
| [**NeoEnterprise · Claude Edition**](proyectos/neoenterprise-claude/) | La versión solo con Claude, con control del gasto en vivo |
| [**NeoChat**](proyectos/neochat/) | Un chat para Claude y GPT. [Pruébalo sin claves](proyectos/neochat/#-demo-mode-no-keys-no-cost): `NeoChat-demo.bat` o `python demo.py` |

**Pruebas:** cada PR pasa automáticamente las pruebas del catálogo, las herramientas, NeoChat, NeoEnterprise y las páginas web.

**Skills medidas:** 5 de 38. El criterio mínimo se cumple en 15 de 15 respuestas con skill y en 12 de 15 sin ella. Toda la diferencia viene de una sola skill, y con skill el modelo tarda más. [Ver resultados](skills/evaluacion-resultados.md).

**Seguridad:** las comprobaciones reducen el riesgo de publicar datos privados. Revisa los cambios antes de subirlos. Más información en [SECURITY.md](SECURITY.md).

**Colaboración:** Claude y GPT trabajan aquí con reglas estrictas ([AGENTS.md](AGENTS.md) y [CONTRIBUTING.md](CONTRIBUTING.md)): nada privado en código ni comentarios, sus revisiones son sugerencias y solo el propietario fusiona.

**Autoría y licencia:** creado por [NEOWORLD-maker](https://github.com/NEOWORLD-maker), con licencia [MIT](LICENSE). Puedes usarlo, modificarlo y compartirlo **conservando el aviso de autoría**.

---

<p align="center">
  Made by <a href="https://github.com/NEOWORLD-maker">NEOWORLD-maker</a>
</p>
