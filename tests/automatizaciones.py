"""Comprueba las plantillas de Make de automatizaciones/ sin conexión ni claves.

1. Filtraciones: ninguna conexión, clave, webhook real, identificador ni correo real.
2. Estructura: identificadores únicos y referencias solo a pasos anteriores.
3. Lógica: calcula las fórmulas de las plantillas con datos ficticios.

El cálculo usa un intérprete propio con las funciones que aparecen en las
plantillas. No sustituye a una ejecución en Make.
"""
import hashlib
import json
import math
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path("automatizaciones")
PLANTILLAS = {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(RAIZ.glob("*/blueprint.json"))}
AHORA = datetime(2026, 1, 31, 9, 0)

# --- 1. Filtraciones ---------------------------------------------------------
PROHIBIDAS = {"__IMTCONN__", "__IMTHOOK__", "hook", "account", "keychain", "apiKeyKeychain", "basicAuthKeychain",
              "apiKeyAccount", "basicAuthAccount", "oAuthAccount", "proxyKeychain", "restore", "teamId",
              "organizationId", "scenarioId", "zone", "headers"}
URLS = {"https://hook.eu1.make.com/pon-aqui-tu-webhook-de-errores"}


def recorrer(x, ruta=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield f"{ruta}/{k}", k, v
            yield from recorrer(v, f"{ruta}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield f"{ruta}/{i}", None, v
            yield from recorrer(v, f"{ruta}/{i}")


def filtraciones(plantilla):
    """Devuelve las rutas sospechosas, nunca el valor."""
    malas = []
    for ruta, clave, valor in recorrer(plantilla):
        if clave in PROHIBIDAS:
            malas.append(ruta)
        if isinstance(valor, int) and not isinstance(valor, bool) and valor > 9999:
            malas.append(ruta)
        if isinstance(valor, str):
            if any(u not in URLS for u in re.findall(r"https?://[^\s\"'<>]+", valor)):
                malas.append(ruta)
            if any(not c.endswith("@example.com") for c in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", valor)):
                malas.append(ruta)
            if re.search(r"(?<![\w-])(?=\w*\d)(?=\w*[A-Za-z])[A-Za-z0-9_]{20,}", valor):
                malas.append(ruta)
    return malas


# --- 2. Estructura -----------------------------------------------------------
def modulos(flujo, antes=()):
    vistos = list(antes)
    for m in flujo:
        yield m, tuple(vistos)
        vistos.append(m["id"])
        yield from modulos(m.get("onerror", []), vistos)
        for r in m.get("routes", []):
            yield from modulos(r["flow"], vistos)


def textos(x):
    if isinstance(x, str):
        yield x
    for _, _, v in recorrer(x):
        if isinstance(v, str):
            yield v


def referencias(texto):
    for expr in re.findall(r"\{\{(.*?)\}\}", texto, re.S):
        yield from (int(n) for n in re.findall(r"(?<![\w.`])(\d+)\.(?=[A-Za-z`_])", re.sub(r'"[^"]*"', '""', expr)))


# --- 3. Intérprete de fórmulas -----------------------------------------------
FICHA = re.compile(r'\s*(?:(?P<t>"[^"]*")|(?P<r>\d+(?:\.(?:`[^`]+`|[A-Za-z_]\w*))+)|(?P<n>\d+(?:\.\d+)?)|(?P<i>[A-Za-z_]\w*)|(?P<o><=|>=|!=|[-+*/<>=|&();]))')
FORMATOS = [("YYYY", "%Y"), ("MM", "%m"), ("DD", "%d"), ("HH", "%H"), ("mm", "%M")]


def formato(f):
    for a, b in FORMATOS:
        f = f.replace(a, b)
    return f


def numero(v):
    return 0 if v in (None, "") else float(v)


def reemplazar(texto, busca, pone):
    m = re.fullmatch(r"/(.*)/g", busca, re.S)
    return re.sub(m[1], pone, texto) if m else texto.replace(busca, pone)


def miles(n, dec, coma, punto):
    entero, _, resto = f"{numero(n):,.{int(dec)}f}".partition(".")
    return entero.replace(",", punto) + (coma + resto if resto else "")


def elegir(v, *resto):
    pares, otro = resto[:-1], resto[-1]
    return next((pares[i + 1] for i in range(0, len(pares), 2) if pares[i] == v), otro)


FUNCIONES = {
    "if": lambda c, a, b: a if c else b, "ifempty": lambda a, b: b if a in (None, "") else a, "switch": elegir,
    "trim": lambda t: str(t).strip(), "lower": lambda t: str(t or "").lower(), "upper": lambda t: str(t or "").upper(),
    "substring": lambda t, a, b: str(t)[int(a):int(b)], "length": len, "replace": reemplazar,
    "ascii": lambda t, _: unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode(),
    "escapeHTML": lambda t: str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"),
    "md5": lambda t: hashlib.md5(t.encode()).hexdigest(), "join": lambda a, s: s.join(map(str, a)),
    "add": lambda a, *v: list(a) + list(v), "map": lambda a, k: [x.get(k) for x in a], "contains": lambda a, v: v in a,
    "floor": math.floor, "abs": abs, "min": min, "parseNumber": lambda v, _: numero(v), "formatNumber": miles,
    "parseDate": lambda t, f: datetime.strptime(t, formato(f)),
    "formatDate": lambda d, f: str(int(d.timestamp())) if f == "X" else d.strftime(formato(f)),
}
CONSTANTES = {"true": True, "emptyarray": [], "uuid": "a1b2c3d4", "executionId": "ejecucion-ficticia"}
NIVELES = [("|",), ("&",), ("=", "!=", "<", ">", "<=", ">="), ("+", "-"), ("*", "/")]
OPERAR = {
    "|": lambda a, b: a or b, "&": lambda a, b: a and b, "=": lambda a, b: a == b, "!=": lambda a, b: a != b,
    "<": lambda a, b: a < b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b,
    "+": lambda a, b: numero(a) + numero(b), "-": lambda a, b: numero(a) - numero(b),
    "*": lambda a, b: numero(a) * numero(b), "/": lambda a, b: numero(a) / numero(b),
}


def calcular(expr, datos):
    fichas, pos = [], 0
    while pos < len(expr.rstrip()):
        m = FICHA.match(expr, pos)
        assert m, "Fórmula no reconocida: " + expr[pos:]
        fichas.append((m.lastgroup, m[m.lastgroup]))
        pos = m.end()
    fichas.append(("o", "fin"))

    def nivel(i):
        if i == len(NIVELES):
            return atomo()
        a = nivel(i + 1)
        while fichas[0][0] == "o" and fichas[0][1] in NIVELES[i]:
            op = fichas.pop(0)[1]
            a = OPERAR[op](a, nivel(i + 1))
        return a

    def atomo():
        clase, v = fichas.pop(0)
        if clase == "t":
            return v[1:-1]
        if clase == "n":
            return float(v)
        if clase == "r":
            paso, *campos = re.findall(r"`[^`]+`|\w+", v)
            dato = datos[int(paso)]
            for c in campos:
                dato = (dato or {}).get(c.strip("`"))
            return dato
        if v == "(":
            dentro = nivel(0)
            assert fichas.pop(0)[1] == ")"
            return dentro
        if clase == "i" and fichas[0][1] == "(":
            fichas.pop(0)
            args = [nivel(0)]
            while fichas[0][1] == ";":
                fichas.pop(0)
                args.append(nivel(0))
            assert fichas.pop(0)[1] == ")", expr
            return FUNCIONES[v](*args)
        return AHORA if v == "now" else CONSTANTES[v]

    r = nivel(0)
    assert fichas == [("o", "fin")], "Sobra texto en la fórmula: " + expr
    return r


def valor(texto, datos):
    if not isinstance(texto, str):
        return texto
    entera = re.fullmatch(r"\{\{((?:(?!\}\}).)*)\}\}", texto, re.S)
    if entera:
        return calcular(entera[1], datos)

    def pieza(m):
        v = calcular(m[1], datos)
        return "" if v is None else str(int(v) if isinstance(v, float) and v.is_integer() else v)
    return re.sub(r"\{\{(.*?)\}\}", pieza, texto, flags=re.S)


def cumple(c, datos):
    a, b, o = valor(c["a"], datos), valor(c.get("b"), datos), c["o"]
    return {"exist": lambda: a not in (None, ""), "text:equal": lambda: str(a) == b, "text:notequal": lambda: str(a) != b,
            "text:pattern": lambda: bool(re.search(b, str(a or ""))), "text:endwith": lambda: str(a).endswith(b),
            "number:equal": lambda: numero(a) == numero(b), "number:greater": lambda: numero(a) > numero(b),
            "number:greaterorequal": lambda: numero(a) >= numero(b),
            "boolean:equal": lambda: a == (b == "true")}[o]()


def pasa(m, datos):
    return "filter" not in m or any(all(cumple(c, datos) for c in grupo) for grupo in m["filter"]["conditions"])


def variables(m, datos):
    return {v["name"]: valor(v["value"], datos) for v in m["mapper"]["variables"]}


def leer(ruta):
    return json.loads((RAIZ / ruta).read_text(encoding="utf-8"))


def tabla(ruta):
    filas = [linea.split("\t") for linea in (RAIZ / ruta).read_text(encoding="utf-8").splitlines()]
    assert all(len(f) == len(filas[0]) for f in filas), f"Columnas desiguales: {ruta}"
    return filas


# --- Comprobaciones ----------------------------------------------------------
assert set(PLANTILLAS) == {"respuesta-a-contactos", "facturas-recibidas", "cobro-de-facturas", "aviso-de-errores"}
PASOS = {}
for nombre, plantilla in PLANTILLAS.items():
    assert not filtraciones(plantilla), (nombre, filtraciones(plantilla))
    pasos = list(modulos(plantilla["flow"]))
    ids = [m["id"] for m, _ in pasos]
    assert len(ids) == len(set(ids)), f"{nombre}: identificadores repetidos"
    PASOS[nombre] = {m["id"]: m for m, _ in pasos}
    for m, antes in pasos:
        propios = {"mapper": m["mapper"], "filter": m.get("filter")}
        for t in textos(propios):
            for ref in referencias(t):
                assert ref in antes, f"{nombre}: el paso {m['id']} usa el {ref}, que no va antes"

# El detector tiene que saltar con ejemplos que sí serían una filtración.
for mala in ({"__IMTCONN__": 1}, {"a": 1234567}, {"a": "https://hook.eu1.make.com/otro"}, {"a": "persona" + "@" + "empresa.es"},
             {"a": "a1b2c3d4e5" * 3}):
    assert filtraciones(mala), "El detector no ve una filtración de prueba"

# Contactos
P = PASOS["respuesta-a-contactos"]
for caso in leer("respuesta-a-contactos/ejemplos.json"):
    d = {1: caso["formulario"]}
    entra = pasa(P[2], d)
    destinos = []
    if entra:
        d[2] = variables(P[2], d)
        d[3] = {"information": caso["respuesta_ia"]}
        destinos = [n for n, i in (("cliente", 6), ("comercial", 7)) if pasa(P[i], d)]
        assert "<script" not in valor(P[7]["mapper"]["content"], d)
        assert re.fullmatch(r"C-20260131-[0-9A-F]{6}", d[2]["referencia"]), d[2]["referencia"]
        fila = P[4]["mapper"]["values"]
        assert len(fila) == len(tabla("respuesta-a-contactos/hoja-contactos.tsv")[0])
        assert P[4]["mapper"]["valueInputOption"] == "RAW", "Una fórmula del formulario se ejecutaría en la hoja"
    assert (entra, destinos) == (caso["esperado"]["entra"], caso["esperado"]["correos"]), caso["caso"]

# Facturas
P = PASOS["facturas-recibidas"]
for caso in leer("facturas-recibidas/ejemplos.json"):
    d = {2: {"filename": caso["archivo"]}}
    assert pasa(P[3], d) == caso["esperado"]["se_lee"], caso["caso"]
    if not caso["esperado"]["se_lee"]:
        continue
    d[3] = {"textResponse": caso["respuesta_ia"]}
    try:
        d[4] = json.loads(valor(P[4]["mapper"]["json"], d))
    except json.JSONDecodeError:
        d[4] = P[22]["mapper"]
    d[6] = {"array": [{"numero": n} for n in caso["ya_apuntadas"]]}
    assert valor(P[7]["mapper"]["filename"], d) == caso["esperado"]["nombre"], valor(P[7]["mapper"]["filename"], d)
    assert variables(P[8], d)["estado"] == caso["esperado"]["estado"], caso["caso"]
assert len(P[9]["mapper"]["values"]) == len(tabla("facturas-recibidas/hoja-facturas.tsv")[0])

# Cobros: recorre 60 días y anota los avisos como haría la hoja
P = PASOS["cobro-de-facturas"]
cabecera, *filas = tabla("cobro-de-facturas/hoja-cobros.tsv")
assert cabecera[6] == "Estado" and P[1]["mapper"]["filter"][0][0]["a"] == "G"
avisos = {}
for fila in filas:
    fila = dict(enumerate(fila))
    AHORA = datetime(2026, 1, 31, 9, 0)
    for _ in range(60):
        d = {1: {str(k): v for k, v in fila.items()}}
        if fila[6] == "Pendiente" and pasa(P[2], d):
            d[2] = variables(P[2], d)
            d[3] = variables(P[3], d)
            if pasa(P[4], d):
                avisos.setdefault(fila[0], []).append((AHORA.strftime("%Y-%m-%d"), int(d[3]["nivel"])))
                if len(avisos) == 1 and len(avisos[fila[0]]) == 1:
                    primer_correo = valor(P[4]["mapper"]["subject"], d) + "\n" + valor(P[4]["mapper"]["content"], d)
                for k, v in P[5]["mapper"]["values"].items():
                    fila[int(k)] = str(valor(v, d))
        AHORA += timedelta(days=1)
assert avisos == {k: [tuple(a) for a in v] for k, v in leer("cobro-de-facturas/esperado.json").items()}, avisos
assert "Recordatorio: factura EJ-001" in primer_correo and "1.210,00 EUR" in primer_correo and "20/01/2026" in primer_correo, primer_correo

# Errores: un correo por fallo y hora, y todos al registro
P = PASOS["aviso-de-errores"]
AHORA, registro, correos = datetime(2026, 1, 31, 9, 0), [], 0
for minuto, fallo in ((0, "A"), (5, "A"), (6, "B"), (70, "A")):
    AHORA = datetime(2026, 1, 31, 9, 0) + timedelta(minutes=minuto)
    d = {1: {"escenario": "Facturas", "modulo": fallo, "mensaje": "<b>fallo</b>", "gravedad": "alta"}}
    d[2] = variables(P[2], d)
    d[4] = {"array": [{"huella": h} for h in registro if h == d[2]["huella"]] or [{"huella": None}]}
    correos += pasa(P[7], d)
    registro.append(d[2]["huella"])
    assert "<b>fallo" not in valor(P[7]["mapper"]["html"], d)
assert (correos, len(registro)) == (3, 4), (correos, len(registro))
d[4] = {"array": [{"huella": ""}]}  # la hoja falla: el correo sale igual
assert pasa(P[7], d)
assert len(P[6]["mapper"]["values"]) == len(tabla("aviso-de-errores/hoja-errores.tsv")[0])

print(f"{len(PLANTILLAS)} plantillas de Make sin filtraciones y con la lógica comprobada")
