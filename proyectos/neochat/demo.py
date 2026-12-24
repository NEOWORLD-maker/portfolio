# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
demo.py: NeoChat con respuestas de ejemplo, sin API keys y sin gastar nada.

Uso:  python demo.py     abre http://127.0.0.1:5051

No hay ninguna IA detrás: los textos están escritos en este archivo. Los motores que hablan con
Anthropic y OpenAI se cambian por uno local, así que no se envía nada a ninguno de los dos.
No lee tus keys ni tus chats: usa una carpeta temporal que se borra al cerrar con Ctrl+C.
"""

import atexit
import logging
import os
import re
import shutil
import sys
import tempfile

# Puerto propio: la demo no comparte página ni preferencias con el NeoChat de verdad.
os.environ.setdefault("NEOCHAT_PORT", "5051")

import buscador  # noqa: E402
import config  # noqa: E402
import contexto  # noqa: E402
import conversar  # noqa: E402
import modelos  # noqa: E402
import server  # noqa: E402

DELAY = 0.05        # segundos entre trozos, para que se vea cómo se escribe la respuesta
SOURCE = {"url": "https://example.com/", "title": "Fuente de ejemplo: la demo no ha consultado ninguna página"}

# Mensajes preparados. "model" y "why" son lo que contesta el modo automático.
TOPICS = [
    {"title": "Automático: una traducción sencilla", "mode": "auto",
     "text": "Traduce al inglés: «La reunión pasa al jueves a las diez»",
     "model": "claude-haiku-5-5", "why": "Es una traducción corta: basta un modelo barato",
     "claude": "**The meeting has been moved to Thursday at ten.**\n\nSi quieres evitar dudas, añade *a.m.*: «at 10 a.m.».",
     "gpt": "**The meeting has been moved to Thursday at 10.**\n\nEn un tono más informal: «We've moved the meeting to Thursday at 10».",
     "synth": "**The meeting has been moved to Thursday at 10 a.m.**\n\nEn un tono más informal: «We've moved the meeting to Thursday at 10»."},
    {"title": "Doble: una decisión con dos opiniones", "mode": "doble", "web": True,
     "text": "Tengo una cafetería que va bien. ¿Abro una segunda o amplío la que tengo?",
     "model": "claude-opus-5-5", "why": "Es una decisión con muchos matices",
     "claude": "**Ampliaría la que tienes**, si en las horas punta se te va gente por falta de sitio.\n\n"
               "- Ya conoces la zona y a tus clientes.\n- No duplicas alquiler ni encargado.\n"
               "- Si sale mal, es más fácil dar marcha atrás.",
     "gpt": "**Probaría la segunda, pero en pequeño**: un puesto temporal antes de firmar un alquiler largo.\n\n"
            "- Compruebas si tu idea funciona en otro barrio.\n- No dependes de un solo local.\n"
            "- Ves si el negocio marcha sin ti delante.",
     "synth": "**Primero mira si el local se te queda pequeño.** De eso depende la respuesta.\n\n"
              "1. Apunta durante dos semanas cuánta gente se va sin sentarse.\n"
              "2. Si es mucha, amplía: es lo que menos riesgo tiene.\n"
              "3. Si no, prueba otro barrio con un puesto temporal antes de alquilar.\n\n"
              "### En qué no coinciden\n\nUna respuesta prefiere ampliar y la otra crecer fuera. Me convence más "
              "ampliar **solo si hay cola**: sin ella, tendrías más mesas vacías."},
    {"title": "Claude: un correo delicado", "mode": "claude",
     "text": "Escribe un correo para avisar a un cliente de que su pedido llega una semana tarde",
     "model": "claude-sonnet-5-5", "why": "Es un texto que pide cuidar el tono",
     "claude": "**Asunto:** Tu pedido llegará una semana más tarde\n\nHola, [nombre]:\n\nTu pedido no llegará el [fecha], "
               "sino el [nueva fecha]. Uno de nuestros proveedores se ha retrasado y deberíamos haberte avisado antes.\n\n"
               "Puedes esperar a la nueva fecha o cancelar y te devolvemos el importe. Responde a este correo con lo "
               "que prefieras.\n\nPerdona las molestias.\n\n[Tu nombre]",
     "gpt": "**Asunto:** Cambio en la fecha de tu pedido\n\nHola, [nombre]:\n\nTe escribo porque tu pedido se retrasa una "
            "semana: la nueva fecha es el [fecha]. Lo sentimos.\n\nSi no te encaja, dímelo y buscamos otra solución.\n\n"
            "Un saludo,\n[Tu nombre]",
     "synth": "**Asunto:** Tu pedido llegará una semana más tarde\n\nHola, [nombre]:\n\nTu pedido se retrasa una semana: "
              "la nueva fecha es el [fecha]. Lo sentimos.\n\nPuedes esperar o cancelar y te devolvemos el importe. "
              "Dime qué prefieres y me ocupo.\n\nUn saludo,\n[Tu nombre]"},
    {"title": "GPT: una explicación, y te propone un recuerdo", "mode": "gpt",
     "text": "Prefiero respuestas cortas. ¿Qué es el margen bruto?",
     "model": "gpt-6.1-terra", "why": "Es una explicación breve y clara", "facts": ["Prefiere respuestas cortas"],
     "claude": "Es lo que te queda de cada venta después de pagar lo que cuesta el producto.\n\n"
               "Vendes un café a 3,00 € y te cuesta 1,20 €: ganas 1,80 €, un **60 %** del precio.",
     "gpt": "Lo que queda del precio tras pagar el producto.\n\n| Café | Importe |\n|---|---|\n| Precio | 3,00 € |\n"
            "| Coste | 1,20 € |\n| **Margen bruto** | **1,80 € (60 %)** |\n\nFalta restar alquiler, sueldos e impuestos.",
     "synth": "Es lo que queda del precio tras pagar el producto: un café a 3,00 € que cuesta 1,20 € deja 1,80 €, un "
              "**60 %**.\n\nDe ahí aún salen alquiler, sueldos e impuestos."},
]
GENERIC = {
    "claude": "Aquí verías la respuesta de **Claude** a tu mensaje.\n\nEn la demo no hay ninguna IA que lo lea: este texto "
              "está escrito de antemano. Para ver respuestas preparadas, abre un chat nuevo y pulsa uno de los ejemplos.",
    "gpt": "Aquí verías la respuesta de **GPT** a tu mensaje.\n\nEste texto está escrito de antemano, porque en la demo "
           "no hay ninguna IA que lo lea. En un chat nuevo tienes ejemplos con respuestas preparadas.",
    "synth": "Aquí verías **una sola respuesta** hecha con las de Claude y GPT, y en qué no coinciden.\n\nEn la demo no hay "
             "ninguna IA que lea tu mensaje. En un chat nuevo tienes ejemplos con respuestas preparadas.",
}
FILE = ("Ejemplo de la demo.md", "# Archivo de ejemplo\n\nLo ha creado el modo demo de NeoChat, sin ninguna IA.\n"
        "Con tu API key, aquí tendrías el Word, Excel, PowerPoint o PDF que pidas.\n")


def topic_for(text: str) -> dict:
    """El ejemplo preparado que corresponde al mensaje, o {} si no hay ninguno."""
    wanted = buscador.words(text)
    return next((t for t in TOPICS if buscador.words(t["text"]) == wanted), {})


def write(provider: str, system: str, turns: list) -> tuple[str, dict]:
    """El texto de ejemplo para esta petición y el tema al que pertenece."""
    last = turns[-1]["text"]
    if system == contexto.SUMMARY_SYSTEM:
        asked = [t["text"].splitlines()[0][:120] for t in turns[:-1]
                 if t["role"] == "user" and t["text"] and not t["text"].startswith("<resumen")]
        return "**Resumen de ejemplo.** Has preguntado:\n\n" + "\n".join("- " + a for a in asked), {}
    titles = re.findall(r'<conversacion id="[AB]" titulo="([^"]*)">', last)
    if len(titles) == 2:
        return ("Aquí verías **un resumen que junta los dos chats**, con sus coincidencias, sus contradicciones y los "
                f"siguientes pasos.\n\n- Primer chat: {titles[0]}\n- Segundo chat: {titles[1]}"), {}
    question, synthesis, _ = last.partition(conversar.SYNTHESIS.split("{a}")[0])
    topic = topic_for(question)
    return (topic or GENERIC)["synth" if synthesis else provider], topic


class Engine:
    """Las mismas funciones que motor_claude.py y motor_gpt.py, sin conexión con nadie."""

    def __init__(self, provider: str):
        self.provider = provider

    def stream(self, client, model, system, turns, *, web, docs, cancel, **_):
        text, topic = write(self.provider, system, turns)
        written, stop = 0, "ok"
        cancel.wait(DELAY * 8)
        for piece in re.findall(r"\S+\s*", text):
            if cancel.is_set():
                stop = "cancel"
                break
            written += len(piece)
            yield {"type": "text", "text": piece}
            cancel.wait(DELAY)
        size = contexto.estimate(system) + contexto.turns_tokens(turns)
        yield {"type": "end", "cost": modelos.cost(model, size, written // 3), "model": model, "served": model,
               "stop": stop, "error": None, "sources": [SOURCE] if web and topic.get("web") else [],
               "files": [(FILE[0], FILE[1].encode())] if docs and stop == "ok" else []}

    def ask_json(self, client, model, system, prompt, schema, prefix=""):
        asked = prompt.rpartition("<mensaje>")[2].partition("</mensaje>")[0]
        topic, fields = topic_for(asked), schema["properties"]
        if "encontrados" in fields:
            # Nadie entiende aquí el significado: NeoChat busca por palabras y la página lo dice.
            raise RuntimeError("La demo no busca por significado.")
        if "modelo" in fields:
            answer = {"modelo": topic.get("model", "claude-sonnet-5-5"), "dificultad": "low", "crear_archivo": False,
                      "motivo": topic.get("why", "Elección fija de la demo: no hay ninguna IA que lea tu mensaje")}
        else:
            answer = {"recuerdos": topic.get("facts", [])}
        return answer, modelos.cost(model, contexto.estimate(system + prompt), 50)


def activate(folder: str) -> None:
    """Cambia los motores por los de ejemplo y aparta tus datos y tus keys."""
    config.DATA_DIR, config.ENV_FILE = folder, os.path.join(folder, ".env")
    config.DEMO = [{k: t[k] for k in ("title", "text", "mode")} for t in TOPICS]
    for provider in conversar.NAMES:
        conversar.ENGINES[provider] = Engine(provider)
        server._clients[provider] = "demo"      # ocupa el sitio del cliente: nunca se crea uno real


if __name__ == "__main__":
    for out in (sys.stdout, sys.stderr):
        try:
            out.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    logging.basicConfig(level=logging.ERROR)
    data = tempfile.mkdtemp(prefix="neochat-demo-")
    atexit.register(shutil.rmtree, data, ignore_errors=True)
    activate(data)
    print(f"\n  NeoChat, modo demo  ->  http://127.0.0.1:{server.PORT}"
          "\n  Respuestas de ejemplo: sin keys, sin IA y sin gasto.\n  Ctrl+C para cerrarlo\n")
    server.app.run(host="127.0.0.1", port=server.PORT, threaded=True)
