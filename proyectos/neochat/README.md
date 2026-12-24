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
| 🔭 **Recall search by meaning** | When your message refers to something already compressed, a small, cheap model reads the old part and picks up to 4 fragments **by meaning, not by shared words**. It must quote each one word for word; NeoChat checks that the quote really exists and discards the fragment if it doesn't. What is sent is always your saved text. The answer shows the quotes. |
| 💶 **Spending limits** | Estimated cost of each answer, a cap per chat that you set, and a permission request every few dollars. |
| 📎 **Files** | Reads images, PDF, TXT, MD and CSV. Creates Word, Excel, PowerPoint and PDF. |
| 🔎 **Web search** | With sources listed under the answer. |
| 🧬 **Merge chats** | Joins two conversations into a new one that you can continue. |

## 🚀 Getting started

You need [Python 3.10+](https://www.python.org/downloads/) and an API key from [Anthropic](https://platform.claude.com), [OpenAI](https://platform.openai.com/api-keys) or both. API usage is billed separately from Claude and ChatGPT subscriptions. Double mode needs both keys.

**Windows:** double-click `NeoChat.bat`. The first time it installs its libraries in `.venv`, inside the project folder, without touching the rest of your computer.

**Any system:**

```bash
pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:5050 and paste your key.

## 🎭 Demo mode: no keys, no cost

**Windows:** double-click `NeoChat-demo.bat`. **Any system:** after installing the libraries, run `python demo.py` and open http://127.0.0.1:5051.

| Automatic mode picks a model | Double mode merges two answers |
|---|---|
| ![NeoChat in demo mode: a translation labelled as a sample answer, with the model chosen and the reason](capturas/demo-automatico.png) | ![NeoChat in demo mode: one merged answer, where the two disagree, and both originals](capturas/demo-doble.png) |

*Sample answers written by hand, not produced by Claude or GPT.*

- **There is no AI behind it.** The answers are fixed texts in `demo.py`. A banner stays on screen, every answer is labelled «Respuesta de ejemplo» and costs are marked as simulated. The interface is in Spanish.
- **Nothing is sent to Anthropic or OpenAI.** The two engines are replaced by a local one, and the demo neither reads nor accepts API keys. As in the normal app, your browser downloads two display libraries from jsDelivr.
- **Your real chats are not touched.** The demo uses a temporary folder, deleted when you close it with Ctrl+C.
- The start page has four prepared examples. Any other message gets a text saying that no AI has read it. You can also try memory, compression, merging, spending caps and file creation (a sample text file). Recall search works by words here, not by meaning.

## 🧩 How it is built

| File | Role |
|---|---|
| `server.py` | Local web server and security checks |
| `conversar.py` | Runs each message: routing, double answers, compression, spending |
| `motor_claude.py`, `motor_gpt.py` | One engine per provider, with the same interface |
| `ayudantes.py` | Small-model tasks: model picker, search by meaning and memory suggestions |
| `contexto.py` | What is sent to the models, and how much of it |
| `buscador.py` | Cuts the old part into fragments, checks the quotes and holds the word-search fallback |
| `almacen.py` | Chats, files and memory on your disk |
| `modelos.py` | Models, prices and pairs |
| `chat.html`, `static/` | The page |
| `demo.py` | Demo mode: sample answers and a local engine |
| `pruebas.py`, `test_limites.py`, `test_demo.py` | Tests with the real SDKs and simulated servers, spending limits, and a demo that never uses the network |
| `comprobar_buscador.py` | Measures with your own key whether the search is right (under 0.05 $ per provider) |

## 🛡️ Privacy and security

- Chats, memory and files are saved **only on your computer**, in `datos/`. Keys are saved in `.env`. Neither is encrypted, and git ignores both.
- What you write, your attachments and your approved memories are sent to the provider that answers. In double mode, and whenever you switch models, **both providers see the conversation**. Internal tasks (summary, search, memory) use the same provider as the model you chose; in automatic and double mode, Claude if you have its key.
- The server listens only on `127.0.0.1` and rejects requests coming from other websites. NeoChat has no tool to run commands or change files on your computer.
- Model output is sanitised, external images are blocked and no executable files are accepted.
- The memory filter rejects text that looks like passwords, keys or card numbers, but no filter is perfect: don't paste secrets in a chat.

## ⚠️ Limits

- **Costs are estimates** from public prices (December 2026). The exact bill is on each provider's website. A single answer can go slightly over the cap when it uses web search or creates files, so set a spending limit in your provider account too.
- Two models agreeing does not prove that something is true.
- Double mode costs and takes roughly 3 to 4 times more than one model.
- Compression loses detail: models get a summary of the older part, and the recall search brings back what your message needs. The quote check proves that a fragment is real, **not that the model chose the best one**: it can still miss something. Run `python comprobar_buscador.py` (on Windows, `.\NeoChat.bat comprobar`) to measure it with your key on 30 questions. The search reads old messages and text files, not images or PDF. Above about 80,000 tokens of old text, it reads the most similar and most recent parts. If the small model fails, it falls back to a strict word search and the page says so.
- The automated tests use simulated servers. They check the app, not the quality of the models. **This first version has not been tried with real API keys yet**, so the accuracy of the recall search has not been measured.

## 📉 What compressing earlier saves

Estimated cost of a whole chat with Claude Sonnet 5.5, compressing at 100,000 tokens without recall search, and at 30,000 with it. Simulated with made-up messages, public prices and the 5-minute cache, so it is not a real bill.

| Messages you send | 100,000, no search | 30,000 + search |
|---|---|---|
| 20 | no change | no change |
| 60, one after another | 0.59 $ | 0.55 $ |
| 60, 20 minutes apart | 3.54 $ | 2.24 $ |
| 150, one after another | 1.65 $ | 1.71 $ |
| 150, 20 minutes apart | 12.97 $ | 6.19 $ |

The saving comes from compressing earlier; the search costs a little. Each message that recovers fragments adds up to about 0.004 $ more, not included above.

## 👤 Author and license

Created by [NEOWORLD-maker](https://github.com/NEOWORLD-maker). Released under the [MIT License](LICENSE): you can use, modify and share it, as long as you **keep the copyright notice**.

## 🇪🇸 Español

**NeoChat** es un chat que funciona en tu ordenador y habla con **Claude y GPT** en la misma conversación.

- 🎯 **Automático:** un modelo pequeño y barato lee tu mensaje y elige el más adecuado. La respuesta dice cuál es y por qué, y puedes repetirla con otro.
- 🤝 **Doble:** Claude y GPT responden a la vez y uno de los dos, por turnos, escribe una sola respuesta y señala en qué no coinciden. Las dos originales quedan a un clic.
- 💬 **Claude o GPT:** hablas con el modelo que elijas y puedes cambiar en mitad de la conversación.
- 🧠 **Memoria:** te propone qué recordar y solo guarda lo que apruebas. También puede guardar sola o estar apagada. Puedes corregir o borrar cada recuerdo.
- 🗜️ **Contexto:** a partir de 30.000 tokens (ajustable), comprime lo antiguo en un resumen. El chat completo sigue guardado.
- 🔭 **Búsqueda por significado en lo antiguo:** si preguntas por algo ya comprimido, un modelo barato lee la parte antigua y elige los fragmentos que de verdad hacen falta, aunque uses otras palabras. Debe copiar una cita literal de cada uno y NeoChat comprueba que existe; si no, lo descarta. La cita demuestra que el texto es real, no que sea la mejor elección: con `python comprobar_buscador.py` (en Windows, `.\NeoChat.bat comprobar`) puedes medir sus aciertos con tu key.
- ⚠️ **Primera versión:** las pruebas automáticas usan servidores simulados; todavía no se ha probado con API keys reales.
- 💶 **Gasto:** coste estimado de cada respuesta, un tope por chat que fijas tú y un aviso cada cierta cantidad.
- 📎 **Archivos e internet:** lee imágenes, PDF, TXT, MD y CSV; crea Word, Excel, PowerPoint y PDF; busca en internet con fuentes.
- 🧬 **Fusionar chats:** junta dos conversaciones en una nueva.

**Cómo usarlo:** en Windows, doble clic en `NeoChat.bat` (instala sus librerías en `.venv`, dentro del proyecto). En otros sistemas, `pip install -r requirements.txt` y `python server.py`. Abre http://127.0.0.1:5050 y pega tu API key de Anthropic, de OpenAI o las dos.

**Modo demo, sin claves y sin gasto:** en Windows, doble clic en `NeoChat-demo.bat`. En otros sistemas, `python demo.py` y abre http://127.0.0.1:5051. No hay ninguna IA detrás: son respuestas de ejemplo escritas a mano, cada una con su etiqueta, y el gasto es simulado. No se envía nada a Anthropic ni a OpenAI, no lee tus claves y no toca tus chats: usa una carpeta temporal que se borra al cerrar con Ctrl+C. La página de inicio trae cuatro ejemplos preparados.

![Inicio de NeoChat en modo demo, con cuatro ejemplos para probar](capturas/demo-inicio.png)

**Privacidad:** los chats, la memoria y los archivos se guardan solo en tu ordenador, sin cifrar. Lo que escribes se envía al proveedor que responde; en el chat doble, o si cambias de modelo, **los dos ven la conversación**.

**Límites:** el gasto es una estimación y una respuesta puede pasarse un poco del tope; pon también un límite en la web de tu proveedor. Que los dos modelos coincidan no demuestra que algo sea cierto.

**Autoría y licencia:** creado por [NEOWORLD-maker](https://github.com/NEOWORLD-maker), con licencia [MIT](LICENSE). Puedes usarlo, modificarlo y compartirlo **conservando el aviso de autoría**.
