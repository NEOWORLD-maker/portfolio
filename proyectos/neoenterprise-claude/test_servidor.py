"""Pruebas del servidor con un cliente simulado: sin clave, sin red y sin gasto."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as N
import io
import json
import unittest
from unittest.mock import MagicMock, patch

import agents
import server

LOCAL = f"http://127.0.0.1:{server.PORT}"
PDF = b"%PDF-1.7\n%%EOF"


class Flujo(list):
    """Imita el stream de eventos del SDK, que se usa con «with»."""
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class Servidor(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.carpeta = Path(carpeta.name)
        self.cliente = MagicMock()
        self.cliente.beta.sessions.retrieve.return_value = N(usage=N(list_cost={"amount": "137"}))
        ids = {"opus": {"agent_id": "a1", "agent_version": 1},
               "sonnet": {"agent_id": "a2", "agent_version": 1}, "environment_id": "e1",
               "config_version": agents.CONFIG_VERSION, "network_mode": agents.network_mode()}
        for parche in (
            patch.dict(server._state, {"client": self.cliente, "ids": ids, "uploads": {}}),
            patch.dict(server._pending_confirm, clear=True),
            patch.object(server, "AVISO_USD", 5.0),
            patch.object(server.config, "MEMORIA_FILE", str(self.carpeta / "memoria.json")),
            patch.object(server.tempfile, "mkdtemp", self._mkdtemp),
        ):
            parche.start()
            self.addCleanup(parche.stop)
        self.web = server.app.test_client()

    def _mkdtemp(self, prefix=""):
        self.temporal = self.carpeta / (prefix + "descarga")
        self.temporal.mkdir()
        return str(self.temporal)

    def pedir(self, metodo, ruta, **kw):
        return self.web.open(ruta, method=metodo, base_url=LOCAL, **kw)

    def conversar(self, *eventos):
        self.cliente.beta.sessions.events.stream.return_value = Flujo(eventos)
        r = self.pedir("POST", "/chat", json={"session_id": "s1", "message": "hola"})
        return [json.loads(l[6:]) for l in r.get_data(as_text=True).splitlines() if l.startswith("data: ")]

    # ── Acceso ──
    def test_rechaza_peticiones_de_otras_webs(self):
        self.assertEqual(self.pedir("GET", "/status").status_code, 200)
        self.assertEqual(self.web.get("/status", base_url="http://otra.example").status_code, 403)
        for cabecera in ({"Origin": "https://otra.example"}, {"Sec-Fetch-Site": "cross-site"},
                         {"Sec-Fetch-Site": "same-site"}):
            with self.subTest(cabecera=cabecera):
                self.assertEqual(self.pedir("GET", "/status", headers=cabecera).status_code, 403)
        propia = {"Origin": LOCAL, "Sec-Fetch-Site": "same-origin"}
        self.assertEqual(self.pedir("GET", "/status", headers=propia).status_code, 200)

    def test_un_error_interno_no_muestra_detalles(self):
        self.cliente.beta.sessions.create.side_effect = RuntimeError("detalle interno")
        with self.assertLogs(server.app.logger, "ERROR"):
            r = self.pedir("POST", "/new-session", json={})
        self.assertEqual(r.status_code, 500)
        self.assertNotIn("detalle interno", r.get_data(as_text=True))

    # ── Gasto ──
    def test_aviso_no_se_apaga_con_un_valor_raro(self):
        for valor, esperado in (("5", 5), ("2,5", 2.5), ("0", 0), ("nan", 5), ("inf", 5), ("-1", 5), ("x", 5)):
            with self.subTest(valor=valor):
                self.assertEqual(server._aviso(valor), esperado)

    def test_la_sesion_se_crea_con_limite(self):
        self.cliente.beta.sessions.create.return_value = N(id="s1")
        self.assertEqual(self.pedir("POST", "/new-session", json={"model": "opus"}).status_code, 200)
        extra = self.cliente.beta.sessions.create.call_args.kwargs["extra_body"]
        self.assertEqual(extra["budget"]["max_list_cost"], {"amount": "500", "currency": "USD"})

    def test_pausa_por_gasto_y_seguir(self):
        recibido = self.conversar(
            N(type="session.status_idle", stop_reason=N(type="budget_reached")),
            N(type="agent.message", content=[N(type="text", text="sigo")]),
            N(type="session.status_idle", stop_reason=N(type="end_turn")))
        self.assertEqual([e["type"] for e in recibido], ["budget", "text", "usage", "done"])
        self.assertEqual(recibido[0]["spent"], 1.37)
        r = self.pedir("POST", "/seguir", json={"session_id": "s1"}).get_json()
        self.assertEqual(r["next"], 6.37)
        limite = self.cliente.beta.sessions.update.call_args.kwargs["extra_body"]["budget"]
        self.assertEqual(limite["max_list_cost"]["amount"], "637")

    def test_detener_interrumpe(self):
        self.assertEqual(self.pedir("POST", "/stop", json={"session_id": "s1"}).status_code, 200)
        self.assertEqual(self.cliente.beta.sessions.events.send.call_args.kwargs["events"],
                         [{"type": "user.interrupt"}])

    # ── Permisos ──
    def test_solo_se_confirma_lo_pendiente_y_una_vez(self):
        cuerpo = {"session_id": "s1", "event_id": "t1", "allow": True}
        self.assertEqual(self.pedir("POST", "/confirm", json=cuerpo).status_code, 404)
        self.cliente.beta.sessions.events.send.assert_not_called()
        recibido = self.conversar(
            N(type="agent.tool_use", id="t1", name="bash", input={"command": "ls"}, evaluated_permission="ask"),
            N(type="session.status_idle", stop_reason=N(type="end_turn")))
        self.assertEqual(recibido[0]["type"], "confirm")
        self.assertEqual(self.pedir("POST", "/confirm", json=cuerpo).status_code, 200)
        enviado = self.cliente.beta.sessions.events.send.call_args.kwargs["events"][0]
        self.assertEqual((enviado["tool_use_id"], enviado["result"]), ("t1", "allow"))
        self.assertEqual(self.pedir("POST", "/confirm", json=cuerpo).status_code, 404)

    # ── Archivos ──
    def test_subida_rechaza_tipos_y_contenido_falso(self):
        for nombre, datos in (("a.exe", b"MZ"), ("a.svg", b"<svg/>"), ("a.pdf", b"MZ")):
            with self.subTest(nombre=nombre):
                r = self.pedir("POST", "/upload", data={"file": (io.BytesIO(datos), nombre)})
                self.assertEqual(r.status_code, 415)
        self.cliente.beta.files.upload.assert_not_called()

    def descargar(self, nombre, datos):
        self.cliente.beta.files.download.return_value.write_to_file = lambda ruta: Path(ruta).write_bytes(datos)
        return self.pedir("GET", f"/download/f1/{nombre}")

    def test_descarga_valida_y_no_deja_copia(self):
        r = self.descargar("plan.pdf", PDF)
        self.assertEqual((r.status_code, r.data), (200, PDF))
        self.assertIn("attachment", r.headers["Content-Disposition"])
        self.assertFalse(self.temporal.exists())

    def test_descarga_rechaza_documentos_cortados(self):
        self.assertEqual(self.descargar("plan.docx", b"cortado").status_code, 422)
        self.assertFalse(self.temporal.exists())

    def test_descarga_rechaza_tipos_con_codigo(self):
        for nombre in ("a.exe", "a.svg", "a.html", "a.xlsm"):
            with self.subTest(nombre=nombre):
                self.assertEqual(self.pedir("GET", f"/download/f1/{nombre}").status_code, 403)

    # ── Memoria ──
    def test_guardar_resume_con_haiku(self):
        ficha = {"nombre": "Ejemplo", "sector": "", "descripcion_breve": "", "fase_actual": "idea",
                 "archivos_generados": [], "decisiones_clave": [], "proximos_pasos": []}
        self.cliente.messages.create.return_value = N(
            stop_reason="end_turn", content=[N(type="text", text=json.dumps(ficha))])
        for _ in range(2):  # el mismo proyecto se actualiza, no se duplica
            r = self.pedir("POST", "/memoria/actualizar", json={"transcript": "Usuario: hola"})
            self.assertEqual(r.status_code, 200)
        self.assertEqual(self.cliente.messages.create.call_args.kwargs["model"], server.MEMORY_MODEL)
        self.assertEqual(len(self.pedir("GET", "/memoria").get_json()["proyectos"]), 1)


if __name__ == "__main__":
    unittest.main()
