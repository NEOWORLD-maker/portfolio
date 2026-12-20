"""Regresiones de presupuesto y compresión. Ejecutar con python -m unittest test_limites."""
from contextlib import ExitStack
import threading
import unittest
from types import SimpleNamespace as Obj
from unittest.mock import Mock, patch

import conversar
import modelos
import motor_gpt


class Limites(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.conv = {"cap": 1, "spent": 0, "summary": {"count": 2, "text": "anterior"},
                     "messages": [{"role": "user", "text": "Me gusta la fotografía"}]}
        stack.enter_context(patch.object(conversar.almacen, "get", return_value=self.conv))
        stack.enter_context(patch.object(conversar.config, "settings", return_value={"memory_mode": "auto"}))
        self.turn = conversar.Turn(conversar.Job(), "chat", {"gpt": Mock()}, str, {})
        self.model = "gpt-6.1-terra"

    def test_resumen_parcial(self):
        with patch.object(conversar.contexto, "summary_turns", return_value=[]), \
                patch.object(conversar.almacen, "update") as save, \
                patch.object(self.turn, "ask", return_value={"stop": "max", "text": "parcial"}):
            with self.assertRaises(conversar.Stop):
                self.turn.compress(8)
            save.assert_not_called()

    def test_memoria_sin_saldo(self):
        with patch.object(conversar.almacen, "memory", return_value={"items": [], "pending": []}), \
                patch.object(motor_gpt, "ask_json") as ask:
            for spent in (1, 0.99999):
                self.conv["spent"] = spent
                self.turn.remember()
            ask.assert_not_called()

    def test_busquedas(self):
        self.conv["cap"] = 0.05
        plan = self.turn.plan(self.model, [], "", False, web=True)
        self.assertEqual(plan["max_tool_calls"], 4)
        self.assertLessEqual(modelos.cost(self.model, 0, plan["max_tokens"]) +
                             4 * modelos.SEARCH_COST, self.conv["cap"])
        with self.assertRaises(conversar.CapReached):
            self.turn.plan(self.model, [], "", False, 0.3, web=True)

    def cancelar(self, event):
        cancel = threading.Event()

        class Stream:
            def __iter__(self):
                cancel.set()
                yield event

            def close(self):
                pass

        client = Mock()
        client.responses.create.return_value = Stream()
        events = list(motor_gpt.stream(client, self.model, "abc", [{"role": "user", "text": "x", "recall": "def"}],
                                       web=False, docs=False, effort="low", max_tokens=2000,
                                       max_cost=1, cancel=cancel))
        self.assertEqual(events[-1]["stop"], "cancel")
        return events[-1]["cost"]

    def test_cancelacion_sin_uso(self):
        self.assertEqual(self.cancelar(Obj(type="response.created")), modelos.cost(self.model, 3, 0))

    def test_cancelacion_al_terminar_busqueda(self):
        event = Obj(type="response.output_item.done", item=Obj(type="web_search_call"))
        self.assertAlmostEqual(self.cancelar(event), modelos.SEARCH_COST + modelos.cost(self.model, 3, 0))

    def test_cancelacion_con_uso(self):
        usage = Obj(input_tokens=500, output_tokens=80)
        event = Obj(type="response.completed", response=Obj(usage=usage))
        self.assertEqual(self.cancelar(event), modelos.cost(self.model, 500, 80))
