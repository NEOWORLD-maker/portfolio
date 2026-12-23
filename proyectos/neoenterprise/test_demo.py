"""El modo demo: aislado de tus claves y de internet, y con cifras que cuadran.

  python -m unittest -v test_demo      (necesita las dependencias de requirements.txt)
"""
import importlib.util
import io
import json
import os
import socket
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path

if not all(importlib.util.find_spec(m) for m in ("flask", "anthropic")):
    raise unittest.SkipTest("Instala antes las dependencias: pip install -r requirements.txt")

os.environ["ANTHROPIC_API_KEY"] = os.environ["OPENAI_API_KEY"] = "tu-clave-aqui"

import demo
import config
import demo_ejemplo as ejemplo
import documentos
import server

demo.RITMO = 0
app = demo.preparar()


class Demo(unittest.TestCase):
    def setUp(self):
        self.web = app.test_client()
        self.local = {"base_url": f"http://127.0.0.1:{server.PORT}"}

    def post(self, ruta, datos):
        return self.web.post(ruta, json=datos, **self.local)

    def sesion(self, motor="claude"):
        return self.post("/new-session", {"engine": motor, "model": "opus"}).json["session_id"]

    def chat(self, sid, mensaje, **extra):
        r = self.post("/chat", {"session_id": sid, "message": mensaje, "display": mensaje, **extra})
        eventos = [json.loads(l[6:]) for l in r.get_data(as_text=True).splitlines() if l.startswith("data: ")]
        self.assertEqual(eventos[-1]["type"], "done")
        return "".join(e.get("text", "") for e in eventos), eventos

    def test_no_sale_a_internet(self):
        with socket.socket() as s, self.assertRaises(PermissionError):
            s.connect(("example.com", 443))
        with socket.socket() as s, self.assertRaises(PermissionError):
            s.connect_ex(("api.anthropic.com", 443))

    def test_ignora_claves_y_datos_del_usuario(self):
        self.assertNotIn("ANTHROPIC_API_KEY", os.environ)
        self.assertNotIn("OPENAI_API_KEY", os.environ)
        for ruta in (config.ENV_FILE, config.IDS_FILE, config.MEMORIA_FILE, config.CONVERSACIONES_FILE):
            self.assertEqual(os.path.dirname(ruta), demo.CARPETA)
        self.assertEqual(self.post("/setup", {"api_key": "tu-clave-aqui"}).status_code, 403)
        self.assertEqual(self.web.post("/upload", **self.local).status_code, 403)
        self.assertFalse(os.path.exists(config.ENV_FILE))

    def test_cada_sugerencia_tiene_su_respuesta(self):
        temas = [demo.tema(m) for _, m in ejemplo.SUGERENCIAS]
        self.assertEqual(temas, ["validar", "plan", "modelo", "captacion", "ayudas"])
        self.assertEqual(demo.tema("¿Qué hora es?"), "otra")
        # La memoria que antepone la web no decide el tema.
        self.assertEqual(demo.tema("[CONTEXTO PREVIO]\nplan de empresa\n\n[MENSAJE DEL USUARIO]\nhola"), "otra")

    def test_documentos_en_los_dos_motores(self):
        for motor in ("claude", "gpt"):
            with self.subTest(motor):
                sid = self.sesion(motor)
                texto, _ = self.chat(sid, "Prepara el plan de empresa en Word")
                self.assertIn("ficticias", texto)
                archivo, = self.web.get(f"/files/{sid}", **self.local).json["files"]
                r = self.web.get(f"/download/{archivo['id']}/{archivo['name']}", **self.local)
                self.assertEqual(r.status_code, 200)
                with zipfile.ZipFile(io.BytesIO(r.data)) as z:
                    self.assertIn("EJEMPLO", z.read("word/document.xml").decode())

    def test_permiso(self):
        for permitir in (True, False):
            with self.subTest(permitir=permitir):
                sid = self.sesion()

                def decidir():
                    while self.web_aux.post("/confirm", json={"session_id": sid, "tool_use_id": "demo_permiso",
                                                              "allow": permitir}, **self.local).status_code != 200:
                        threading.Event().wait(0.01)
                self.web_aux = app.test_client()
                hilo = threading.Thread(target=decidir, daemon=True)
                hilo.start()
                _, eventos = self.chat(sid, "Hazme el modelo financiero en Excel")
                hilo.join(5)
                self.assertIn("confirm", [e["type"] for e in eventos])
                self.assertEqual(len(self.web.get(f"/files/{sid}", **self.local).json["files"]), int(permitir))

    def test_memoria_y_fusion(self):
        sid = self.sesion()
        texto, _ = self.chat(sid, "TAREA INTERNA: genera la memoria", record=False)
        self.assertIn("ficticia", json.loads(texto)["proyectos"][0]["nombre"])
        muestra = [c["id"] for c in self.web.get("/conversations", **self.local).json["conversations"] if c["messages"]]
        texto, _ = self.chat(self.sesion("gpt"), "", merge=muestra[:2])
        self.assertIn("Fusión", texto)

    def test_las_cifras_cuadran(self):
        anterior = dict(ejemplo.SUPUESTOS)["Caja inicial (€)"]
        for m in ejemplo.BASE:
            self.assertEqual(m["inicial"], anterior)
            self.assertEqual(m["inicial"] + m["cobros"] - m["pagos"], m["final"])
            anterior = m["final"]
        for clave, (nombre, crear) in ejemplo.ARCHIVOS.items():
            with self.subTest(clave), tempfile.TemporaryDirectory() as d:
                ruta = Path(d, nombre)
                ruta.write_bytes(crear())
                self.assertIsNone(documentos.comprobar(ruta))


if __name__ == "__main__":
    unittest.main()
