# 🏢 NeoEnterprise · Claude Edition

**AI business consultant for entrepreneurs, hardened and cost-optimised** · Consultor empresarial con IA, blindado y optimizado en coste

NeoEnterprise turns Claude into a startup consultant: it validates business ideas, researches markets, finds public funding and **generates real documents** (business plans in Word, financial models in Excel, pitch decks in PowerPoint and PDF reports). This edition runs **only on Claude** and is tuned for security and low spend.

> **Which edition should I use?** [NeoEnterprise](../neoenterprise/) is the main one: Claude **and** GPT, conversation history and chat merging. This edition is smaller and adds spend control: a live meter, a pause every $5 that lets you continue, and a Stop button. · **¿Cuál uso?** La [principal](../neoenterprise/) tiene Claude y GPT, historial y fusión de chats. Esta es más pequeña y añade control del gasto: contador en vivo, pausa cada 5 $ con opción de seguir y botón Detener.

<p>
  <img src="https://img.shields.io/badge/Claude-Managed_Agents-D97757?style=flat-square&logo=anthropic&logoColor=white" alt="Claude Managed Agents">
  <img src="https://img.shields.io/badge/Python-Flask-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python Flask">
  <img src="https://img.shields.io/badge/Skills-docx_·_xlsx_·_pptx_·_pdf-6D28D9?style=flat-square" alt="Skills">
  <img src="https://img.shields.io/badge/Security-human_in_the_loop-16A34A?style=flat-square" alt="Human in the loop">
</p>

> 🇪🇸 [Versión en español más abajo](#-español)

---

## ✨ Features

| Feature | How it works |
|---|---|
| 🧠 **Smart model routing** | Complex tasks (business plans, financial models, funding research) go to **Claude Opus**; quick questions go to **Claude Sonnet**, which costs half. The user can also choose manually. |
| 📄 **Real documents** | Anthropic's **docx, xlsx, pptx and pdf Skills**, shown in a side panel ready to download. |
| 🔎 **Live web research** | Searches official sources (ENISA, CDTI, Kit Digital, Horizon Europe, EIC…) before answering about grants. |
| 🛡️ **You approve risky actions** | When the agent's safety classifier is unsure about an action, the chat shows **Allow / Deny** buttons and the agent waits for you. Blocked actions are shown in red. |
| 💸 **Live spend meter** | The header shows what the conversation has cost so far. Every **$5** Anthropic pauses the agent and the chat asks: **Continue (+$5)** or **Stop here**. |
| ⏹ **Stop button** | Interrupts the agent instantly, so it stops spending. |
| 📎 **File uploads** | PDF, TXT and images go straight to the model; Word, Excel, PowerPoint and CSV are mounted **read-only** in the sandbox. |
| 💾 **Cheap memory** | "Save" summarises the project with **Claude Haiku** (fractions of a cent) instead of a full agent turn, and greets you where you left off without calling the API. |
| 🔑 **Plug and play** | On first launch the web asks for your Anthropic API key, checks it, saves it locally and creates the agents. |

## 🔒 Security

| Layer | Protection |
|---|---|
| **Your computer** | The agent runs in Anthropic's cloud sandbox, never on your machine. The server listens only on `127.0.0.1` and rejects any request whose `Host`, `Origin` or `Sec-Fetch-Site` shows it does not come from the app itself (CSRF / DNS rebinding). |
| **Agent tools** | Unknown tools are off and default to *ask*. Read/search tools are allowed; code, file writes and page reads pass an automatic safety classifier, and anything doubtful comes to you. |
| **Internet** | `NEOENTERPRISE_RED=oficial` locks the sandbox and the web tools to an allowlist of official funding sources. The default (`abierta`) allows open research. |
| **Prompt injection** | The system prompt treats web pages and files as data, never as instructions. The page has a strict **Content-Security-Policy**: even if a malicious page tricked the agent into writing a tracking image or link, the browser refuses to load it (`img-src 'self'`, `connect-src 'self'`). Markdown is sanitised with DOMPurify and links open with `noopener noreferrer`. |
| **Uploads** | Extension allowlist, MIME type decided by the server, file signature check (a renamed `.exe` is rejected), and only files uploaded through the app can be attached. |
| **Downloads** | Never executables, macro documents, HTML or SVG; safe filenames; empty or truncated Word, Excel, PowerPoint and PDF files are refused; the temporary copy is deleted right away. |
| **Secrets** | The API key lives only in a local `.env` (git-ignored) and is sent only to Anthropic. No key ever enters the sandbox. |

## 💸 Cost controls

- **Spend warnings enforced by Anthropic:** every **$5** (`NEOENTERPRISE_AVISO_USD`, `0` = off) the session pauses and nothing more is spent until you choose to continue or stop. A live meter shows the running cost of the conversation (the small Haiku summary when you press Save is billed separately and not included).
- **Routing**: Sonnet for quick questions, Opus only when the task needs it.
- **Effort tuned per model** and prompt rules that limit web searches and keep chat answers short.
- **Memory with Haiku** and a compact project card instead of the whole memory file.
- **No API call** to greet you or to show your project dashboard.

## 🏗️ Architecture

```mermaid
flowchart LR
    U[👤 User<br/>browser] -->|chat · files| W[chat.html<br/>web UI]
    W -->|HTTP + SSE| S[server.py<br/>Flask · 127.0.0.1]
    S -->|classify| R{Router}
    R --> C[Claude Opus / Sonnet<br/>Managed Agents]
    C --> T[Web search ·<br/>docx · xlsx · pptx · pdf]
    C -. ask .-> W
    S -->|summary| H[Claude Haiku]
    S <-->|local| M[(memoria.json)]
```

| File | Role |
|---|---|
| `server.py` | Flask server: setup, routing, sessions, streaming, permissions, uploads/downloads, memory |
| `agents.py` | **Single source of truth** for the consultant: prompt, models, tools, network and skills |
| `chat.html` | Single-file web interface |
| `documentos.py` | Basic PDF and Office structure checks before download |
| `config.py` | Loads, validates and saves the API key in `.env` |
| `setup.py` | Optional: create the agents from the terminal |
| `update_agents.py` | Applies changes made in `agents.py` to your existing agents |
| `test_servidor.py`, `test_documentos.py` | Tests with a simulated client: no key, no cost |
| `make_icon.py` | Generates the app icon |
| `NeoEnterprise.bat` | One-click launcher for Windows |

## 🚀 Run it

```bash
pip install -r requirements.txt
python server.py              # open http://127.0.0.1:5000 and paste your API key
```

On Windows just double-click `NeoEnterprise.bat`. Get a key at [console.anthropic.com](https://console.anthropic.com/settings/keys); it requires access to Managed Agents (beta). Usage is billed to your own Anthropic account.

Optional settings go in `.env` (see `.env.example`). To customise the consultant, edit `agents.py`: then raise `CONFIG_VERSION` in the same file: the app applies the changes the next time you open a conversation (or run `python update_agents.py`).

Tests need no key and spend nothing: `python -m unittest -v test_servidor test_documentos`. They do not measure the quality of the model's answers, and the document check does not verify figures or formulas: review them before you use them.

## 🧭 How it was built

Designed and directed by me, built with **Claude Code** as my development partner: I defined the product, the business logic and the user experience, and iterated with the AI on the implementation.

---

## 👤 Author and license

Created by [NEOWORLD-maker](https://github.com/NEOWORLD-maker). Released under the [MIT License](LICENSE): you can use, modify and share it, as long as you **keep the copyright notice**.

## 🇪🇸 Español

**NeoEnterprise · Edición Claude** convierte a Claude en un consultor de startups: valida ideas, investiga mercados, busca financiación pública y **genera documentos reales** en Word, Excel, PowerPoint y PDF. Esta edición funciona **solo con Claude** y está pensada para gastar poco y ser muy segura.

**Seguridad:**
- 🖥️ El agente trabaja en la nube de Anthropic y **nunca toca tu ordenador**. La app solo responde a tu propio navegador.
- 🛡️ **Tú das permiso:** si el sistema de seguridad duda de una acción, el chat te muestra **Permitir / Denegar** y el agente espera.
- 🌐 Con `NEOENTERPRISE_RED=oficial` el agente solo puede visitar fuentes oficiales de ayudas.
- 🧱 Política de contenido estricta: aunque una web engañara al agente, tu navegador no enviaría datos a ningún otro sitio.
- 📎 Solo se aceptan archivos de tipos permitidos y se comprueba que el contenido coincide con la extensión. Al descargar, se rechazan los documentos vacíos o cortados.
- 🔑 La clave solo vive en un `.env` local y solo se envía a Anthropic.

**Gasto:**
- 💸 **Contador de gasto en vivo** y **aviso cada 5 $**: el agente se pausa y tú eliges **Seguir (+5 $)** o **Detener**. Mientras decides no gasta nada.
- 🧠 Sonnet para lo rápido, Opus solo cuando hace falta.
- 💾 Guardar el proyecto lo resume **Haiku** por céntimos, y saludar o mostrar tu panel no gasta nada.
- ⏹ Botón **Detener** para cortar al agente en seco.

**Cómo usarlo:** `pip install -r requirements.txt` y `python server.py` (o doble clic en `NeoEnterprise.bat`). Abre la web, pega tu API key de Anthropic y listo.

**Autoría y licencia:** creado por [NEOWORLD-maker](https://github.com/NEOWORLD-maker), con licencia [MIT](LICENSE). Puedes usarlo, modificarlo y compartirlo **conservando el aviso de autoría**.
