"""Pruebas locales. No requieren claves, SDK ni llamadas externas."""
import queue
import unittest
from types import SimpleNamespace as Obj
from unittest.mock import Mock

import eventos
import gpt_agent as gpt
from presupuesto import budget_setting, plan, MAX_TOOL_CALLS, MAX_OUTPUT_TOKENS


class Presupuesto(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.client.containers.create.return_value = Obj(id="container")
        self.sid = gpt.new_session(self.client, "opus")
        self.state = gpt._sessions[self.sid]
        self.state["model"] = "gpt-6.3-astra"
        self.addCleanup(gpt._sessions.pop, self.sid)

    def chat(self, budget=3):
        return gpt.stream_chat(self.client, self.sid, "hola", [], budget)

    def test_saldo_minimo(self):
        self.state["spent"] = 2.99
        self.assertEqual(list(self.chat())[0]["type"], "error")
        self.client.containers.create.assert_not_called()
        self.client.responses.create.assert_not_called()

    def test_plan(self):
        limits = plan(self.state, .10, "", "hola", [], True)
        self.assertTrue(1 <= limits.calls < MAX_TOOL_CALLS)
        self.assertTrue(512 <= limits.tokens < MAX_OUTPUT_TOKENS)
        total = .03 + limits.calls * .01 + (limits.tokens * 40 + limits.estimated_input * 10) / 1e6
        self.assertLessEqual(total, .10)
        self.state["context_tokens"] = 20000
        with self.assertRaises(ValueError):
            plan(self.state, .10, "", "hola", [], False)

    def test_config(self):
        for raw in ("nan", "inf", "-1", "x"):
            self.assertEqual(budget_setting(raw), 3)
        self.assertEqual(budget_setting("0,25"), .25)
        self.assertEqual(plan(self.state, 0, "", "", [], True).tokens, MAX_OUTPUT_TOKENS)

    def test_precio_desconocido(self):
        self.state["model"] = "sin-precio"
        self.assertEqual(list(self.chat())[0]["type"], "error")
        self.client.containers.create.assert_not_called()

    def test_uso_y_reanudacion(self):
        usage = Obj(input_tokens=1000, output_tokens=100)
        self.client.responses.create.return_value = [
            Obj(type="response.output_item.done", item=Obj(type="web_search_call")),
            Obj(type="response.completed", response=Obj(id="resp", usage=usage))]
        self.assertEqual(list(self.chat())[-1]["type"], "done")
        self.assertAlmostEqual(self.state["spent"], .052)
        saved = gpt.export_state(self.sid)
        gpt._sessions.pop(self.sid)
        self.assertTrue(gpt.restore_session(self.sid, saved))
        self.assertEqual(gpt.export_state(self.sid)["context_tokens"], 1100)

    def test_interrupcion_y_concurrencia(self):
        self.client.responses.create.return_value = [Obj(type="response.output_text.delta", delta="hola")]
        first = self.chat()
        self.assertEqual(next(first)["type"], "text")
        self.assertEqual(list(self.chat())[0]["type"], "error")
        self.assertEqual(list(first)[0]["type"], "error")
        self.client.responses.create.assert_called_once()
        self.assertGreater(self.state["spent"], .03)
        self.assertNotIn(self.sid, gpt._active)

    def test_caducado(self):
        self.state.update(container_id="old", spent=2.95)
        self.client.containers.retrieve.return_value = Obj(status="expired")
        self.assertEqual(list(self.chat())[0]["type"], "error")
        self.client.containers.create.assert_not_called()

    def test_persistir_sin_consumidor(self):
        events = queue.Queue()
        saved = []
        self.client.responses.create.return_value = []
        eventos.producir(self.chat, events, lambda: saved.append(gpt.export_state(self.sid)))
        self.assertGreater(saved[0]["spent"], .03)
        self.assertEqual(events.get_nowait()["type"], "error")
        self.assertIsNone(events.get_nowait())

    def test_contexto_largo_sin_descuento_de_cache(self):
        self.state["context_tokens"] = 200_000
        limits = plan(self.state, 1.80, "", "", [], False)
        self.assertEqual(limits.estimated_input, 200_256)
        total = 1.60 + .00256 + limits.calls * .01 + limits.tokens * .00004
        self.assertLessEqual(total, 1.80)
        with self.assertRaises(ValueError):
            plan(self.state, 1.60, "", "", [], False)
