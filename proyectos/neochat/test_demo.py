# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""La demo no usa keys, no llama a nadie y marca lo que enseña. Ejecutar con python -m unittest test_demo."""
import json
import os
import shutil
import socket
import tempfile
import unittest
from unittest.mock import patch

import almacen
import config
import conversar
import demo
import server

HOST = {"Host": f"127.0.0.1:{server.PORT}"}


def forbidden(*args, **kwargs):
    raise AssertionError("La demo ha intentado usar la red o un cliente real")


class Demo(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp(prefix="neochat-demo-")
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        fake = "sk-ant-" + "x" * 40             # una key en el equipo no debe cambiar nada
        for change in (patch.dict(os.environ, {"ANTHROPIC_API_KEY": fake, "OPENAI_API_KEY": "sk-" + "x" * 40}),
                       patch.dict(conversar.ENGINES), patch.dict(server._clients),
                       patch.multiple(config, DATA_DIR=config.DATA_DIR, ENV_FILE=config.ENV_FILE, DEMO=None),
                       patch.object(demo, "DELAY", 0), patch.object(socket.socket, "connect", forbidden),
                       patch.object(socket, "getaddrinfo", forbidden),
                       patch("anthropic.Anthropic", forbidden), patch("openai.OpenAI", forbidden)):
            change.start()
            self.addCleanup(change.stop)
        demo.activate(folder)
        self.folder, self.web = folder, server.app.test_client()

    def talk(self, text, mode="manual", model="claude-sonnet-5-5", **extra):
        r = self.web.post("/chat", headers=HOST, json={"text": text, "mode": mode, "model": model,
                                                       "pair": "equilibrado", **extra})
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        events = [json.loads(line[6:]) for line in r.get_data(as_text=True).splitlines() if line.startswith("data: ")]
        found = {e["type"]: e for e in events}
        self.assertNotIn("error", found, found.get("error"))
        return found

    def test_ejemplos_en_todos_los_modos(self):
        for topic in demo.TOPICS:
            answer = self.talk(topic["text"], "auto")["answer"]["message"]
            self.assertEqual((answer["model"], answer["reason"]), (topic["model"], topic["why"]))
            for provider, model in (("claude", "claude-sonnet-5-5"), ("gpt", "gpt-6.2-sol")):
                self.assertEqual(self.talk(topic["text"], model=model)["answer"]["message"]["text"], topic[provider])
            answer = self.talk(topic["text"], "doble")["answer"]["message"]
            self.assertEqual(answer["text"], topic["synth"])
            self.assertEqual([o["text"] for o in answer["originals"]], [topic["claude"], topic["gpt"]])

    def test_otros_mensajes_dicen_que_no_hay_ia(self):
        for mode, model in (("manual", "claude-sonnet-5-5"), ("manual", "gpt-6.2-sol"), ("auto", ""), ("doble", "")):
            self.assertIn("no hay ninguna IA", self.talk("¿Qué tiempo hace?", mode, model)["answer"]["message"]["text"].replace("\n", " "))

    def test_la_pagina_sabe_que_es_una_demo(self):
        state = self.web.get("/state", headers=HOST).get_json()
        self.assertEqual([d["text"] for d in state["demo"]], [t["text"] for t in demo.TOPICS])
        with self.web.get("/", headers=HOST) as page:
            self.assertIn('id="demo"', page.get_data(as_text=True))

    def test_no_acepta_ni_guarda_keys(self):
        r = self.web.post("/keys", headers=HOST, json={"claude": "sk-ant-" + "y" * 40})
        self.assertEqual(r.status_code, 400)
        self.assertFalse(os.path.exists(config.ENV_FILE))
        self.assertTrue(config.ENV_FILE.startswith(self.folder))

    def test_memoria_archivo_fuentes_y_fusion(self):
        found = self.talk(demo.TOPICS[3]["text"], docs=True)
        self.assertEqual(found["memory"]["items"][0]["text"], "Prefiere respuestas cortas")
        self.assertEqual(found["answer"]["message"]["files"][0]["name"], demo.FILE[0])
        other = self.talk(demo.TOPICS[1]["text"], web=True)
        self.assertEqual(other["answer"]["message"]["sources"], [demo.SOURCE])
        merged = self.talk("", merge=[found["start"]["conversation_id"], other["start"]["conversation_id"]])
        self.assertIn("junta los dos chats", merged["answer"]["message"]["text"])

    def test_comprimir_y_buscar_por_palabras(self):
        cid = self.talk("El fontanero se llama Ramiro y cobra 45 euros")["start"]["conversation_id"]
        for text in ("Háblame de volcanes", "Recomiéndame una película"):
            self.talk(text, conversation_id=cid)
        self.web.post("/compress/" + cid, headers=HOST).get_data()
        self.assertIn("Resumen de ejemplo", almacen.get(cid)["summary"]["text"])
        with self.assertLogs("neochat", "WARNING"):
            found = self.talk("¿Cuánto cobra el fontanero?", conversation_id=cid)
        self.assertEqual([r["by"] for r in found["answer"]["message"]["recalled"]], ["palabras"])


if __name__ == "__main__":
    unittest.main()
