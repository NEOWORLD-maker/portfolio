# 💬 NeoChat

**One chat, two AIs** · Un chat, dos inteligencias artificiales

NeoChat is a local chat app that talks to **Claude and GPT** in the same conversation. It can pick the best model for each message, or ask both at once and merge their answers into one.

<p>
  <img src="https://img.shields.io/badge/Claude-Messages_API-8C2F5B?style=flat-square&logo=anthropic&logoColor=white" alt="Claude Messages API">
  <img src="https://img.shields.io/badge/OpenAI-Responses_API-0B6B57?style=flat-square&logo=openai&logoColor=white" alt="OpenAI Responses API">
  <img src="https://img.shields.io/badge/Python-Flask-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python Flask">
</p>

> 🇪🇸 [Versión en español más abajo](#-español)

## ✨ Features

| Feature | How it works |
|---|---|
| 🎯 **Automatic mode** | A small, cheap model reads your message and picks the most suitable one of seven. The answer shows which model was used and why, and you can repeat it with another. |
| 🤝 **Double mode** | Claude and GPT answer at the same time, then one of them (they take turns) writes a single answer and says where they disagree. The two originals stay one click away. |
| 💬 **Single model** | Talk only to the Claude or GPT model you choose, and switch at any point of the conversation. |
| 🧠 **Memory you control** | NeoChat suggests things worth remembering and saves only what you approve. It can also save automatically, or be turned off. Every memory can be edited or deleted. |
| 🗜️ **Context compression** | A meter shows how full the conversation is. From 30,000 tokens (adjustable), older messages are summarised; the full chat stays saved. You can also compress by hand. |
| 🔭 **Recall search** | When your message refers to something already compressed, a local search finds the original fragments (up to 4) and sends only those. The answer shows which ones were used. |
| 💶 **Spending limits** | Estimated cost of each answer, a cap per chat that you set, and a permission request every few dollars. |
| 📎 **Files** | Reads images, PDF, TXT, MD and CSV. Creates Word, Excel, PowerPoint and PDF. |
| 🔎 **Web search** | With sources listed under the answer. |
| 🧬 **Merge chats** | Joins two conversations into a new one that you can continue. |

## 🚀 Getting started

You need [Python 3.10+](https://www.python.org/downloads/) and an API key from [Anthropic](https://platform.claude.com), [OpenAI](https://platform.openai.com/api-keys) or both. API usage is billed separately from Claude and ChatGPT subscriptions. Double mode needs both keys.

**Windows:** double-click `NeoChat.bat`.

**Any system:**

```bash
pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:5050 and paste your key.

**Try it without a key:** `python pruebas.py --demo` opens the app with simulated answers, at no cost.

## 🧩 How it is built

| File | Role |
|---|---|
| `server.py` | Local web server and security checks |
| `conversar.py` | Runs each message: routing, double answers, compression, spending |
| `motor_claude.py`, `motor_gpt.py` | One engine per provider, with the same interface |
| `ayudantes.py` | Model picker and memory suggestions |
| `contexto.py` | What is sent to the models, and how much of it |
| `buscador.py` | Finds old fragments: BM25 plus spreading to neighbouring messages, adapted from the author's *Supernova* repo map |
| `almacen.py` | Chats, files and memory on your disk |
| `modelos.py` | Models, prices and pairs |
| `chat.html`, `static/` | The page |
| `pruebas.py` | Tests with the real SDKs and simulated servers |

## 🛡️ Privacy and security

- Chats, memory and files are saved **only on your computer**, in `datos/`. Keys are saved in `.env`. Neither is encrypted, and git ignores both.
- What you write, your attachments and your approved memories are sent to the provider that answers. In double mode, and whenever you switch models, **both providers see the conversation**.
- The server listens only on `127.0.0.1` and rejects requests coming from other websites. NeoChat has no tool to run commands or change files on your computer.
- Model output is sanitised, external images are blocked and no executable files are accepted.
- The memory filter rejects text that looks like passwords, keys or card numbers, but no filter is perfect: don't paste secrets in a chat.

## ⚠️ Limits

- **Costs are estimates** from public prices (December 2026). The exact bill is on each provider's website. A single answer can go slightly over the cap when it uses web search or creates files, so set a spending limit in your provider account too.
- Two models agreeing does not prove that something is true.
- Double mode costs and takes roughly 3 to 4 times more than one model.
- Compression loses detail: models get a summary of the older part. The recall search recovers some of it, but it matches **words, not meaning**: in a small test it found 20 of 21 questions that reused words from the chat and 0 of 5 asked in entirely different words. It reads old messages and text files, not images or PDF.
- The automated tests use simulated servers. They check the app, not the quality of the models.

## 📉 What compressing earlier saves

Estimated cost of a whole chat with Claude Sonnet 5.5, compressing at 100,000 tokens without recall search, and at 30,000 with it. Simulated with made-up messages, public prices and the 5-minute cache; the search was forced to its worst case, so it is not a real bill.

| Messages you send | 100,000, no search | 30,000 + search |
|---|---|---|
| 20 | no change | no change |
| 60, one after another | 0.59 $ | 0.60 $ |
| 60, 20 minutes apart | 3.54 $ | 2.22 $ |
| 150, one after another | 1.65 $ | 1.64 $ |
| 150, 20 minutes apart | 12.97 $ | 5.72 $ |

The saving comes from compressing earlier. The search adds a little cost and brings back details that compression would lose.

## 👤 Author and license

Created by [NEOWORLD-maker](https://github.com/NEOWORLD-maker). Released under the [MIT License](LICENSE): you can use, modify and share it, as long as you **keep the copyright notice**.

## 🇪🇸 Español

**NeoChat** es un chat que funciona en tu ordenador y habla con **Claude y GPT** en la misma conversación.

- 🎯 **Automático:** un modelo pequeño y barato lee tu mensaje y elige el más adecuado. La respuesta dice cuál es y por qué, y puedes repetirla con otro.
- 🤝 **Doble:** Claude y GPT responden a la vez y uno de los dos, por turnos, escribe una sola respuesta y señala en qué no coinciden. Las dos originales quedan a un clic.
- 💬 **Claude o GPT:** hablas con el modelo que elijas y puedes cambiar en mitad de la conversación.
- 🧠 **Memoria:** te propone qué recordar y solo guarda lo que apruebas. También puede guardar sola o estar apagada. Puedes corregir o borrar cada recuerdo.
- 🗜️ **Contexto:** a partir de 30.000 tokens (ajustable), comprime lo antiguo en un resumen. El chat completo sigue guardado.
- 🔭 **Búsqueda en lo antiguo:** si preguntas por algo ya comprimido, busca en tu ordenador los fragmentos originales y envía solo esos. La respuesta enseña cuáles. Busca por palabras, no por significado.
- 💶 **Gasto:** coste estimado de cada respuesta, un tope por chat que fijas tú y un aviso cada cierta cantidad.
- 📎 **Archivos e internet:** lee imágenes, PDF, TXT, MD y CSV; crea Word, Excel, PowerPoint y PDF; busca en internet con fuentes.
- 🧬 **Fusionar chats:** junta dos conversaciones en una nueva.

**Cómo usarlo:** en Windows, doble clic en `NeoChat.bat`. En otros sistemas, `pip install -r requirements.txt` y `python server.py`. Abre http://127.0.0.1:5050 y pega tu API key de Anthropic, de OpenAI o las dos. Para verlo sin key y sin gastar: `python pruebas.py --demo`.

**Privacidad:** los chats, la memoria y los archivos se guardan solo en tu ordenador, sin cifrar. Lo que escribes se envía al proveedor que responde; en el chat doble, o si cambias de modelo, **los dos ven la conversación**.

**Límites:** el gasto es una estimación y una respuesta puede pasarse un poco del tope; pon también un límite en la web de tu proveedor. Que los dos modelos coincidan no demuestra que algo sea cierto.

**Autoría y licencia:** creado por [NEOWORLD-maker](https://github.com/NEOWORLD-maker), con licencia [MIT](LICENSE). Puedes usarlo, modificarlo y compartirlo **conservando el aviso de autoría**.
