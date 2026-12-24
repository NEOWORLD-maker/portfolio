# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
demo.py — NeoEnterprise en modo demo: sin claves, sin IA y sin gasto.

  pip install -r requirements.txt
  python demo.py            → abre http://127.0.0.1:5001

Usa la misma web y el mismo servidor que la app real, pero cambia los clientes de
Anthropic y OpenAI por otros que devuelven respuestas preparadas (demo_ejemplo.py).

  - No lee tu .env ni tus claves, y no toca tus conversaciones ni tu memoria:
    trabaja en una carpeta temporal que se borra al parar con Ctrl+C.
  - Cualquier conexión de este proceso hacia fuera de tu ordenador se bloquea.
"""

import atexit
import json
import os
import queue
import re
import shutil
import socket
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from types import SimpleNamespace as Obj


# ── Aislamiento: tiene que ir antes de importar el servidor ───────────────────

def _bloquear_red() -> None:
    """Red de seguridad: aunque algo intentara llamar a una API, la conexión falla."""
    def vigilar(original):
        def conectar(self, direccion):
            if self.family in (socket.AF_INET, socket.AF_INET6) and direccion[0] not in ("127.0.0.1", "::1", "localhost"):
                raise PermissionError("El modo demo no se conecta a internet.")
            return original(self, direccion)
        return conectar
    socket.socket.connect = vigilar(socket.socket.connect)
    socket.socket.connect_ex = vigilar(socket.socket.connect_ex)


_bloquear_red()
for _nombre in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY"):
    os.environ.pop(_nombre, None)
os.environ.setdefault("NEOENTERPRISE_PORT", "5001")   # la app real usa el 5000: pueden convivir

import config

CARPETA = tempfile.mkdtemp(prefix="neodemo-")
atexit.register(shutil.rmtree, CARPETA, ignore_errors=True)
config.ENV_FILE = os.path.join(CARPETA, ".env")
config.IDS_FILE = os.path.join(CARPETA, "ids.json")
config.MEMORIA_FILE = os.path.join(CARPETA, "memoria.json")
config.CONVERSACIONES_FILE = os.path.join(CARPETA, "conversaciones.json")

import agents
import demo_ejemplo as ejemplo
import gpt_agent
import historial
import server

RITMO = 0.03            # segundos entre trozos de texto, para que se vea escribir
ESPERA_PERMISO = 600    # segundos esperando Permitir / Denegar antes de darlo por denegado
_archivos: dict[str, list] = {}     # sesión → archivos «generados»
_permisos: dict[str, queue.Queue] = {}


# ── Guion: qué se responde a cada mensaje ─────────────────────────────────────

_TEMAS = [
    ("plan", r"plan de (empresa|negocio)|business plan|\bword\b"),
    ("modelo", r"excel|financier|\bcaja\b|numeros|escenario"),
    ("captacion", r"client|captar|captacion|vender|ventas|marketing"),
    ("ayudas", r"ayuda|subvenci|enisa|cdti|financiacion"),
    ("validar", r"valid|buena idea|riesgo|viab"),
]


def tema(mensaje: str) -> str:
    if mensaje.startswith("TAREA INTERNA"):
        return "memoria"
    if mensaje.startswith("TAREA: FUSIONAR"):
        return "fusion"
    if mensaje.startswith("[CONTEXTO SESIONES PREVIAS]"):
        return "saludo"
    # La web antepone la memoria al primer mensaje: solo cuenta lo que escribió el usuario.
    texto = server._normalize(mensaje.rsplit("[MENSAJE DEL USUARIO]", 1)[-1])
    return next((nombre for nombre, patron in _TEMAS if re.search(patron, texto)), "otra")


def guion(sesion: str, mensaje: str, pide_permiso: bool):
    """Eventos ('texto' | 'herramienta' | 'permiso', datos). Al permiso se le responde con send()."""
    t = tema(mensaje)
    if t == "memoria":   # la web espera solo el JSON
        yield "texto", json.dumps(ejemplo.memoria(), ensure_ascii=False)
        return
    respuesta = {"validar": ejemplo.VALIDAR, "captacion": ejemplo.CAPTACION, "ayudas": ejemplo.AYUDAS,
                 "saludo": ejemplo.SALUDO, "fusion": ejemplo.FUSION, "plan": ejemplo.PLAN_CHAT,
                 "modelo": ejemplo.MODELO_CHAT, "otra": ejemplo.OTRA}[t]
    if t in ejemplo.ARCHIVOS:
        nombre = ejemplo.ARCHIVOS[t][0]
        permitido = True
        if t == "modelo" and pide_permiso:
            yield "texto", "Voy a crear el Excel. En la app real, el agente te consulta las acciones dudosas así:"
            permitido = yield "permiso", {"command": f"# Demo: simulado, no se ejecuta nada\ncrear_excel '{nombre}'"}
        else:
            yield "herramienta", {"path": nombre}
        if permitido:
            guardados = _archivos.setdefault(sesion, [])
            if t not in guardados:
                guardados.append(t)
        else:
            respuesta = ejemplo.MODELO_NO
    yield "texto", respuesta + ejemplo.NOTA


def _trozos(texto: str):
    for trozo in re.findall(r"\S+\s*|\s+", texto):
        if RITMO:
            time.sleep(RITMO)
        yield trozo


# ── Cliente simulado de Claude (solo lo que usa server.py) ────────────────────

class _EventosClaude:
    def __init__(self):
        self._mensajes: dict[str, str] = {}

    @contextmanager
    def stream(self, session_id):
        yield self._emitir(session_id)

    def send(self, session_id, events):
        for e in events:
            if e["type"] == "user.message":
                self._mensajes[session_id] = "\n".join(b.get("text", "") for b in e["content"])
            elif e["type"] == "user.tool_confirmation":
                _permisos[session_id].put(e["result"] == "allow")

    def _emitir(self, sesion):
        pasos, respuesta = guion(sesion, self._mensajes.pop(sesion, ""), pide_permiso=True), None
        while True:
            try:
                tipo, datos = pasos.send(respuesta)
            except StopIteration:
                break
            respuesta = None
            if tipo == "texto":
                for trozo in _trozos(datos):
                    yield Obj(type="agent.message", content=[Obj(type="text", text=trozo)])
            elif tipo == "herramienta":
                yield Obj(type="agent.tool_use", name="write", input=datos, id="demo")
            else:
                _permisos[sesion] = queue.Queue()
                yield Obj(type="agent.tool_use", name="bash", input=datos, id="demo_permiso",
                          evaluated_permission="ask")
                try:
                    respuesta = _permisos[sesion].get(timeout=ESPERA_PERMISO)
                except queue.Empty:
                    respuesta = False
        yield Obj(type="session.status_idle", stop_reason=Obj(type="end_turn"))


def _escribir(clave: str, ruta: str) -> None:
    with open(ruta, "wb") as f:
        f.write(ejemplo.ARCHIVOS[clave][1]())


class _Contador:
    def __init__(self):
        self._n, self._cerrojo = 0, threading.Lock()

    def crear_sesion(self, **_):
        with self._cerrojo:
            self._n += 1
            return Obj(id=f"demo_{self._n}")


def _cliente_claude():
    return Obj(beta=Obj(
        sessions=Obj(create=_Contador().crear_sesion, events=_EventosClaude()),
        files=Obj(download=lambda fid: Obj(write_to_file=lambda ruta: _escribir(fid, ruta))),
    ))


# ── Motor GPT simulado ────────────────────────────────────────────────────────

def _chat_gpt(_cliente, sesion, mensaje, _archivos_adjuntos, _tope):
    for tipo, datos in guion(sesion, mensaje, pide_permiso=False):
        if tipo == "texto":
            for trozo in _trozos(datos):
                yield {"type": "text", "text": trozo}
        else:
            yield {"type": "tool_use", "name": "write", "input": datos}
    yield {"type": "done"}


def _lista_archivos(session_id):
    prefijo = "gpt~demo~" if gpt_agent.is_gpt_session(session_id) else ""
    return {"files": [{"id": prefijo + c, "name": ejemplo.ARCHIVOS[c][0]} for c in _archivos.get(session_id, [])]}


# ── Montaje ───────────────────────────────────────────────────────────────────

def _sin_claves_ni_subidas():
    if server.request.path in ("/setup", "/upload"):
        return {"error": "El modo demo no acepta claves ni archivos. Arranca la app normal con: python server.py"}, 403


def _conversaciones_de_muestra() -> None:
    """Una por pestaña, para poder probar el historial y «Fusionar chats» desde el principio."""
    claude = server._state["claude"].beta.sessions.create().id
    gpt = gpt_agent.new_session(None, "opus")
    for sid, motor, pregunta, respuesta in (
            (claude, "claude", ejemplo.SUGERENCIAS[0][1], ejemplo.VALIDAR),
            (gpt, "gpt", ejemplo.SUGERENCIAS[3][1], ejemplo.CAPTACION)):
        historial.create(sid, motor, "opus")
        historial.add_message(sid, "user", pregunta, title_from=pregunta)
        historial.add_message(sid, "assistant", respuesta + ejemplo.NOTA)
    historial.set_gpt_state(gpt, gpt_agent.export_state(gpt))


def preparar():
    """Conecta los motores simulados al servidor real y devuelve la app Flask."""
    agente = {"agent_id": "demo", "agent_version": 1}
    server._state.update(
        claude=_cliente_claude(), gpt=Obj(),
        ids={"environment_id": "demo", "opus": agente, "sonnet": agente,
             "config_version": agents.CONFIG_VERSION, "network_mode": agents.network_mode()},
        demo={"sugerencias": [{"titulo": t, "mensaje": m} for t, m in ejemplo.SUGERENCIAS]},
    )
    # El servidor ve un motor GPT con estas tres piezas cambiadas; el módulo original no se toca.
    server.gpt_agent = Obj(**{
        **vars(gpt_agent),
        "available": lambda: True,      # funciona aunque no esté instalada la librería de OpenAI
        "stream_chat": _chat_gpt,
        "download": lambda _cliente, fid, ruta: _escribir(fid.rsplit("~", 1)[-1], ruta),
    })
    server.app.view_functions["list_files"] = _lista_archivos
    server.app.before_request(_sin_claves_ni_subidas)
    with open(config.MEMORIA_FILE, "w", encoding="utf-8") as f:
        json.dump(ejemplo.memoria(), f, ensure_ascii=False)
    _conversaciones_de_muestra()
    return server.app


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass
    app = preparar()
    print("=" * 50)
    print("  NeoEnterprise · MODO DEMO (sin claves, sin gasto)")
    print(f"  Abre  http://127.0.0.1:{server.PORT}")
    print("  Ctrl+C para parar el servidor")
    print("=" * 50)
    app.run(host="127.0.0.1", port=server.PORT, threaded=True)
