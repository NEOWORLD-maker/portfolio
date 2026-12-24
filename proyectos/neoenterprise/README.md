# 🏢 NeoEnterprise

**AI business consultant for entrepreneurs** · Consultor empresarial con IA para emprendedores

NeoEnterprise is a web app that turns Claude **or GPT** into a startup consultant: it validates business ideas, researches markets, finds public funding and **generates real documents** (business plans in Word, financial models in Excel, pitch decks in PowerPoint and PDF reports).

<p>
  <img src="https://img.shields.io/badge/Claude-Managed_Agents-D97757?style=flat-square&logo=anthropic&logoColor=white" alt="Claude Managed Agents">
  <img src="https://img.shields.io/badge/OpenAI-Responses_API-412991?style=flat-square&logo=openai&logoColor=white" alt="OpenAI Responses API">
  <img src="https://img.shields.io/badge/Python-Flask-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python Flask">
  <img src="https://img.shields.io/badge/Skills-docx_·_xlsx_·_pptx_·_pdf-6D28D9?style=flat-square" alt="Skills">
  <img src="https://img.shields.io/badge/UI-HTML_·_JS-F59E0B?style=flat-square" alt="HTML JS">
</p>

> 🇪🇸 [Versión en español más abajo](#-español)

---

## 🎬 Try the demo (no keys, no cost)

```bash
pip install -r requirements.txt
python demo.py                # open http://127.0.0.1:5001
```

On Windows, double-click `NeoEnterprise-demo.bat`. The interface is in Spanish.

The demo runs the real interface with **prepared answers about Brotes Nimbo, a fictional company**. There is no AI behind it and every figure is invented. You can download a sample business plan (Word) and a financial model (Excel with live formulas), try the *Allow / Deny* prompt and merge two chats.

![Demo start screen with the fictional company Brotes Nimbo](capturas/inicio.png)

| Business plan in Word | Permission prompt |
|---|---|
| ![Sample business plan for a fictional company, with three scenarios](capturas/plan-de-empresa.png) | ![Allow or deny prompt before creating the Excel file](capturas/permiso.png) |

- **Isolated:** it never reads your `.env`, keys, memory or chats. It works in a temporary folder that is deleted when you stop it with Ctrl+C.
- **No API calls:** the Anthropic and OpenAI clients are replaced by simulated ones, and the demo process blocks any connection outside your computer. As in the real app, your browser downloads two display libraries from a public CDN. Without them, answers appear as plain text.
- **Limits:** other questions get a notice instead of an answer, and uploads are disabled.

## ✨ Features

| Feature | How it works |
|---|---|
| 🔀 **Two engines, two tabs** | A **Claude \| GPT** switch at the top: each tab has its own conversations and files, with the same consultant behind both. Use one key or both. |
| 🗂️ **Conversation history** | Every chat is listed in the sidebar of its tab: reopen it and keep going, even after restarting the app. Saved only on your computer (`conversaciones.json`, git-ignored); delete any chat with one click. |
| 🧬 **Merge chats** | Pick two conversations (Claude + GPT, or two of the same engine) and the model you choose reads both, keeps the best of each (agreements, contradictions and which option wins, key figures, next steps) and opens a new conversation to continue from there. |
| 🧠 **Smart model routing** | Each message is classified automatically: complex tasks (business plans, financial models, funding research) go to the powerful model (**Claude Opus** or the flagship GPT); quick questions go to the fast one (**Claude Sonnet** or a lighter GPT) to save cost. The user can also choose manually. |
| 📄 **Real documents** | Claude uses Anthropic's **docx, xlsx, pptx and pdf Skills**; GPT writes them with OpenAI's **Code Interpreter**. Either way they appear in a side panel, ready to download. |
| 🔎 **Live web research** | Searches official sources (ENISA, CDTI, Kit Digital, Horizon Europe, EIC…) before answering about grants and funding. |
| ⚡ **Streaming responses** | Server-Sent Events with automatic keep-alive, to reduce idle timeouts during document generation. |
| 📎 **File uploads** | Attach PDF, Word, Excel, PowerPoint, CSV, text or images. Only these types are accepted; for Claude, Office files are mounted read-only in the cloud sandbox. |
| 💾 **Persistent memory** | Saves a summary of each project (phase, decisions, next steps) and greets you where you left off. |
| 🔑 **Plug and play** | No config files to edit: on first launch the web asks for your API key (Anthropic, OpenAI or both), checks it, saves it locally and creates the agents for you. |
| 🛡️ **Safe by design** | Keys only in a local `.env` (git-ignored); runs only on `127.0.0.1` and rejects requests from other sites; Claude's risky actions are checked by Anthropic and, when in doubt, paused for your **Allow / Deny**; prompt rules against injected instructions from web pages; optional *official-sources-only* network mode; agent output sanitised before rendering; no executables or macro files in or out. |

## 🏗️ Architecture

```mermaid
flowchart LR
    U[👤 User<br/>browser] -->|chat · files| W[chat.html<br/>web UI]
    W -->|HTTP + SSE| S[server.py<br/>Flask]
    S -->|classify| R{Router}
    R -->|Claude tab| C[Claude Opus / Sonnet<br/>Managed Agents]
    R -->|GPT tab| G[GPT models<br/>Responses API]
    C --> T[Web search ·<br/>docx · xlsx · pptx · pdf]
    G --> T
    S <-->|local| M[(memoria.json ·<br/>conversaciones.json)]
```

| File | Role |
|---|---|
| `server.py` | Flask server: first-run setup, routing, sessions, streaming, uploads/downloads, memory |
| `agents.py` | **Single source of truth** for the consultant: prompt, models, tools and skills |
| `gpt_agent.py` | GPT engine: same prompt, OpenAI web search + Code Interpreter, spending cap |
| `presupuesto.py` | GPT pricing and per-request planning |
| `eventos.py` | Background event delivery and state persistence |
| `documentos.py` | Basic PDF and Office structure checks before download |
| `historial.py` | Local conversation history and the merge prompt |
| `chat.html` | Single-file web interface (setup wizard, model selector, files panel) |
| `config.py` | Loads, validates and saves the API keys in `.env` |
| `setup.py` | Optional: create the agents from the terminal instead of the web |
| `update_agents.py` | Applies changes made in `agents.py` to your existing agents (the server also does it on start) |
| `comprobar_gpt.py` | Real end-to-end check of the GPT tab with your key (a few cents, asks first) |
| `demo.py` | Demo mode: the same server with simulated engines, no keys and no network |
| `demo_ejemplo.py` | Demo content: the fictional company, its figures, answers, Word and Excel |
| `test_demo.py` | Demo tests: `python -m unittest -v test_demo` |
| `pruebas.cjs` | Browser tests for phone layout and missing libraries: `node proyectos/neoenterprise/pruebas.cjs` from the repository root |
| `make_icon.py` | Generates the app icon |
| `NeoEnterprise.bat` / `NeoEnterprise-demo.bat` | One-click launchers for Windows (app / demo) |

## 🚀 Run it

```bash
pip install -r requirements.txt
python server.py              # open http://127.0.0.1:5000 and paste your API key(s)
```

That's it. On Windows just double-click `NeoEnterprise.bat`: it installs the dependencies the first time and opens the browser.

You only need one of these keys, or both if you want the two tabs:

- **Claude:** get a key at [console.anthropic.com](https://console.anthropic.com/settings/keys). The first launch checks it, stores it in a local `.env` and creates your two agents (a few seconds, only once). Requires access to Managed Agents (beta).
- **GPT:** get a key at [platform.openai.com](https://platform.openai.com/api-keys). You can add it later: the GPT tab asks for it the first time you open it. Models can be changed with `OPENAI_MODEL_COMPLEX` / `OPENAI_MODEL_FAST` in `.env`. Run `python comprobar_gpt.py` once to confirm your key, models and the Code Interpreter work (costs a few cents and asks before spending).

> ⚠️ Usage is billed to your own Anthropic / OpenAI account.

To customise the consultant, edit `agents.py` and run `python update_agents.py`.

## 🔒 Privacy and cost

- **Local data.** The selected provider processes requests remotely. Local files include `.env`, `neoenterprise_ids.json`, `memoria.json` and `conversaciones.json` (the text of your chats, so you can reopen and merge them; delete chats from the sidebar or delete the file). Executables and macro-enabled documents are never offered for download.
- **What leaves your computer:** your messages, the files you attach and your saved project memory are sent to the provider of the tab you use (Anthropic or OpenAI), including both source transcripts when you merge chats across providers. Claude sessions stay in your Anthropic account until you delete them; OpenAI keeps responses for 30 days by default. The agent also browses the public web to research.
- **Each key goes only to its own provider** and lives only in your local `.env`.
- **No internet for generated code:** GPT's Code Interpreter container is created with networking disabled and expires after 20 minutes of inactivity, so code it writes cannot send your files anywhere.
- **File type filters:** only documents and images can be uploaded or downloaded (allow-list: Office, PDF, CSV, text, images). Executables, macro files, HTML, SVG and ZIP are refused. Temporary downloads are removed after processing. Review files before opening them.
- **Hardened web page:** strict Content-Security-Policy (no external images, frames or forms), agent replies sanitised with DOMPurify, links open in a new tab without referrer, requests from other websites rejected (Host, Origin and Sec-Fetch-Site checks).
- **You stay in control:** in the Claude tab, writing files, running code and opening web pages use Anthropic's `auto` permission mode. Dangerous calls are blocked, and doubtful ones show *Allow / Deny* buttons in the chat.
- **Private research mode:** set `NEOENTERPRISE_RED=oficial` in `.env` and the Claude agent can only reach official public sources (ENISA, CDTI, BOE, europa.eu…), so even a manipulated page could not send your data anywhere else.
- **Budget:** `$3` per chat by default (`NEOENTERPRISE_BUDGET_USD`, `0` disables the limit). Claude uses the provider budget. GPT estimates prior context, input and attachments, then limits tool calls and output before creating a container. Actual charges can exceed estimates, especially for files, search results and interrupted streams. The previous context is reserved at full input price without a cache discount. Only new estimated input includes a 25% margin. Long conversations can therefore stop early. Add custom GPT rates in `presupuesto.py`.

## 🧭 How it was built

Designed and directed by me, built with **Claude Code** as my development partner: I defined the product, the business logic and the user experience, and iterated with the AI on the implementation.

---

## 👤 Author and license

Created by [NEOWORLD-maker](https://github.com/NEOWORLD-maker). Released under the [MIT License](LICENSE): you can use, modify and share it, as long as you **keep the copyright notice**.

## 🇪🇸 Español

**NeoEnterprise** es una aplicación web que convierte a Claude **o a GPT** en un consultor de startups: valida ideas de negocio, investiga mercados, busca financiación pública y **genera documentos reales** (planes de empresa en Word, modelos financieros en Excel, presentaciones para inversores en PowerPoint e informes en PDF).

**🎬 Pruébalo sin claves ni gasto:** `pip install -r requirements.txt` y `python demo.py`, o doble clic en `NeoEnterprise-demo.bat` en Windows. Abre `http://127.0.0.1:5001` y pulsa las preguntas de ejemplo ([capturas](#-try-the-demo-no-keys-no-cost)). Verás la web real con respuestas preparadas sobre **Brotes Nimbo, una empresa ficticia**: no hay IA detrás y todas las cifras son inventadas. Puedes descargar un plan de empresa en Word y un modelo financiero en Excel con fórmulas, probar los botones *Permitir / Denegar* y fusionar dos chats. La demo no lee tu `.env`, tus claves ni tus conversaciones, y su proceso bloquea cualquier conexión fuera de tu ordenador. Como en la app normal, el navegador descarga dos librerías de presentación de un CDN público.

**Lo más destacado:**
- 🔀 **Dos chats en pestañas, Claude y GPT:** cada uno con sus conversaciones y sus archivos. Puedes usar una key o las dos.
- 🗂️ **Historial:** tus conversaciones aparecen en la barra lateral; ábrelas y sigue donde lo dejaste, aunque reinicies la app. Se guardan solo en tu ordenador (`conversaciones.json`).
- 🧬 **Fusionar chats:** elige dos conversaciones (una de Claude y otra de GPT, o dos del mismo) y el modelo que elijas las lee, junta lo mejor de cada una y abre una conversación nueva para seguir desde ahí.
- 🧠 **Enrutado inteligente:** las tareas complejas van al modelo potente y las rápidas al ligero para ahorrar coste.
- 📄 **Documentos reales** en Word, Excel, PowerPoint y PDF (Skills de Anthropic en Claude, Code Interpreter en GPT).
- 🔎 **Búsqueda en fuentes oficiales** de ayudas y subvenciones (ENISA, CDTI, Kit Digital, Horizon Europe…).
- ⚡ **Respuestas en tiempo real** con señales periódicas para reducir los cortes por inactividad.
- 💾 **Memoria de proyectos:** recuerda en qué punto estabas y te propone continuar.
- 🔑 **Listo para usar:** la primera vez la web te pide tu API key (de Anthropic, de OpenAI o ambas), la comprueba y lo configura todo.
- 🛡️ **Seguro:** las claves solo viven en un `.env` local, la app solo funciona en tu ordenador y limpia todo lo que muestra. En Claude, las acciones dudosas te piden permiso con los botones *Permitir / Denegar*, y con `NEOENTERPRISE_RED=oficial` el agente solo puede visitar fuentes oficiales.

**Privacidad y coste:** el agente trabaja en la nube del proveedor y nunca toca tu ordenador. Tus mensajes y archivos se envían solo al proveedor de la pestaña que uses (Anthropic u OpenAI). Cada key va únicamente a su proveedor. Al fusionar chats se envía el texto de ambos al proveedor seleccionado. El presupuesto predeterminado es de 3 $ por conversación. GPT estima el gasto y ajusta herramientas y salida antes de responder. El coste real puede ser superior, especialmente con adjuntos, búsquedas o cortes. El contexto previo se reserva a precio de entrada completo, sin presuponer descuentos de caché. Solo la entrada nueva estimada lleva un margen del 25 %. Los chats largos pueden detenerse antes de agotar el saldo real. Añade las tarifas de modelos personalizados en `presupuesto.py`.

**Cómo usarlo:** `pip install -r requirements.txt` y `python server.py` (o doble clic en `NeoEnterprise.bat` en Windows). Abre la web, pega tu API key de Anthropic, de OpenAI o las dos, y listo. Para comprobar el chat de GPT con tu key de verdad: `python comprobar_gpt.py` (cuesta unos céntimos y pregunta antes). Para cambiar el comportamiento del consultor, edita `agents.py` y ejecuta `python update_agents.py`.

**Autoría y licencia:** creado por [NEOWORLD-maker](https://github.com/NEOWORLD-maker), con licencia [MIT](LICENSE). Puedes usarlo, modificarlo y compartirlo **conservando el aviso de autoría**.

[Pruebas locales y alcance de las comprobaciones](../../docs/comprobaciones.md)
