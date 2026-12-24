# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
demo_ejemplo.py — El contenido del modo demo: una empresa FICTICIA y sus documentos.

Brotes Nimbo no existe. Todas las cifras son supuestos inventados para enseñar cómo
trabaja NeoEnterprise; no son datos de mercado. Los textos, el Word y el Excel salen
del mismo cálculo, así que las cifras coinciden en todas partes.
Los documentos se escriben solo con la biblioteca estándar de Python.
"""

import datetime
import io
import math
import zipfile
from xml.sax.saxutils import escape

EMPRESA = "Brotes Nimbo"
AVISO = "Empresa ficticia. Todas las cifras son supuestos inventados, no datos de mercado."
NOTA = "\n\n*Respuesta preparada del modo demo. Empresa y cifras ficticias.*"

# ── Modelo financiero (euros, sin IVA ni impuestos) ───────────────────────────
SUPUESTOS = [
    ("Caja inicial (€)", 30000),
    ("Inversión inicial, mes 1 (€)", 9000),
    ("Cuota mensual por oficina (€)", 39),
    ("Coste variable mensual por oficina (€)", 15),
    ("Alta cobrada una vez (€)", 60),
    ("Coste del kit de alta (€)", 48),
    ("Costes fijos mensuales (€)", 2900),
    ("Bajas mensuales (% de oficinas)", 0.04),
    ("Factor de altas (1 = caso base)", 1),
]
ALTAS = [10, 14, 18, 22, 25, 28, 30, 32, 34, 36, 38, 40]


def _redondear(x: float) -> int:
    """Como REDONDEAR de Excel (Python redondea 0,5 al par)."""
    return math.floor(x + 0.5)


def calcular(factor: float = 1) -> list[dict]:
    caja, inversion, cuota, variable, alta, kit, fijos, bajas_pct, _ = (v for _, v in SUPUESTOS)
    meses, oficinas = [], 0
    for i, base in enumerate(ALTAS):
        altas = _redondear(base * factor)
        bajas = _redondear(oficinas * bajas_pct)
        oficinas += altas - bajas
        cobros = oficinas * cuota + altas * alta
        pagos = oficinas * variable + altas * kit + fijos + (inversion if i == 0 else 0)
        meses.append({"mes": i + 1, "altas": altas, "bajas": bajas, "oficinas": oficinas,
                      "inicial": caja, "cobros": cobros, "pagos": pagos, "final": caja + cobros - pagos})
        caja += cobros - pagos
    return meses


def eur(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".") + " €"


BASE = calcular()
MINIMO = min(BASE, key=lambda m: m["final"])
POSITIVO = next(m["mes"] for m in BASE if m["cobros"] > m["pagos"])
_S = dict(SUPUESTOS)
MARGEN = _S["Cuota mensual por oficina (€)"] - _S["Coste variable mensual por oficina (€)"]
EQUILIBRIO = math.ceil(_S["Costes fijos mensuales (€)"] / MARGEN)


def _escenarios() -> list[list[str]]:
    filas = [["Escenario", "Oficinas en el mes 12", "Caja mínima", "Caja en el mes 12"]]
    for nombre, factor in (("Pesimista (altas −20 %)", 0.8), ("Base", 1), ("Optimista (altas +20 %)", 1.2)):
        m = calcular(factor)
        filas.append([nombre, str(m[-1]["oficinas"]), eur(min(x["final"] for x in m)), eur(m[-1]["final"])])
    return filas


ESCENARIOS = _escenarios()


def _tabla_md(filas: list[list[str]]) -> str:
    return "\n".join(["| " + " | ".join(filas[0]) + " |", "|" + "---|" * len(filas[0])]
                     + ["| " + " | ".join(f) + " |" for f in filas[1:]])


# ── Plan de empresa (sirve para el Word) ──────────────────────────────────────
PLAN = [
    ("1. Resumen", [
        f"{EMPRESA} instala pequeños huertos de hierbas y hojas verdes en oficinas y los mantiene por una cuota "
        "mensual. Una persona del equipo visita cada oficina una vez al mes, repone las plantas y deja una "
        "propuesta sencilla para usarlas en la comida.",
        f"La cuota es de 39 € al mes y deja {MARGEN} € de margen por oficina. El negocio cubre sus costes fijos "
        f"con {EQUILIBRIO} oficinas activas."]),
    ("2. Problema y propuesta", [
        "Hipótesis: las oficinas de 10 a 50 personas quieren un detalle visible de bienestar para su equipo, "
        "pero nadie se ocupa de cuidarlo.",
        "Propuesta: todo incluido, sin permanencia y sin que nadie de la oficina tenga que regar o podar."]),
    ("3. Cliente y captación", [
        "Cliente inicial: oficinas de 10 a 50 personas y espacios de trabajo compartido de una sola ciudad.",
        "Canales: visita con planta de muestra, acuerdos con espacios compartidos y recomendación de clientes."]),
    ("4. Operaciones", [
        "Una ruta semanal por zonas reduce desplazamientos. El límite que hay que medir es cuántas oficinas "
        "puede atender bien una persona al mes. El modelo no incluye una segunda contratación."]),
    ("5. Plan financiero", [
        f"Con los supuestos del caso base, los cobros superan a los pagos desde el mes {POSITIVO}, algo antes del punto "
        f"de equilibrio gracias a lo que se cobra por las altas nuevas. La caja baja "
        f"hasta {eur(MINIMO['final'])} en el mes {MINIMO['mes']} y termina el año en {eur(BASE[-1]['final'])} "
        f"con {BASE[-1]['oficinas']} oficinas."]),
    ("6. Riesgos y qué comprobar antes", [
        "Que las oficinas paguen: conseguir 10 reservas con señal antes de invertir.",
        "Que se queden: medir las bajas de los tres primeros meses. El modelo supone un 4 % mensual.",
        "Que la ruta sea viable: cronometrar 20 visitas reales."]),
    ("7. Siguientes pasos", [
        "Semana 1: entrevistar a 15 responsables de oficina.",
        "Semanas 2 a 4: probar en 5 oficinas con un precio real.",
        "Mes 2: decidir con los datos de la prueba si se hace la inversión inicial."]),
]


def _zip(partes: dict[str, str]) -> bytes:
    salida = io.BytesIO()
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, xml in partes.items():
            z.writestr(nombre, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + xml)
    return salida.getvalue()


_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PKG = "http://schemas.openxmlformats.org/package/2006"
_TIPO = "application/vnd.openxmlformats-officedocument."


def _tipos(partes: dict[str, str]) -> str:
    return (f'<Types xmlns="{_PKG}/content-types">'
            f'<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            + "".join(f'<Override PartName="/{p}" ContentType="{_TIPO}{t}+xml"/>' for p, t in partes.items())
            + "</Types>")


def _relaciones(destinos: list[tuple[str, str]]) -> str:
    return (f'<Relationships xmlns="{_PKG}/relationships">'
            + "".join(f'<Relationship Id="rId{i}" Type="{_REL}/{tipo}" Target="{destino}"/>'
                      for i, (tipo, destino) in enumerate(destinos, 1)) + "</Relationships>")


def crear_word() -> bytes:
    def p(texto, estilo=""):
        ppr = f'<w:pPr><w:pStyle w:val="{estilo}"/></w:pPr>' if estilo else ""
        return f'<w:p>{ppr}<w:r><w:t xml:space="preserve">{escape(texto)}</w:t></w:r></w:p>'

    def tabla(filas):
        ancho = 9000 // len(filas[0])
        bordes = "".join(f'<w:{b} w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                         for b in ("top", "left", "bottom", "right", "insideH", "insideV"))
        xml = (f'<w:tbl><w:tblPr><w:tblW w:w="9000" w:type="dxa"/><w:tblBorders>{bordes}</w:tblBorders></w:tblPr>'
               "<w:tblGrid>" + f'<w:gridCol w:w="{ancho}"/>' * len(filas[0]) + "</w:tblGrid>")
        for i, fila in enumerate(filas):
            fondo = '<w:shd w:val="clear" w:color="auto" w:fill="FEF3C7"/>' if i == 0 else ""
            xml += "<w:tr>" + "".join(
                f'<w:tc><w:tcPr><w:tcW w:w="{ancho}" w:type="dxa"/>{fondo}</w:tcPr>{p(c, "Celda")}</w:tc>'
                for c in fila) + "</w:tr>"
        return xml + "</w:tbl>" + p("")

    cuerpo = p(f"Plan de empresa: {EMPRESA}", "Title") + p("EJEMPLO. " + AVISO, "Aviso")
    for titulo, parrafos in PLAN:
        cuerpo += p(titulo, "Heading1") + "".join(p(t) for t in parrafos)
        if titulo.startswith("5."):
            cuerpo += tabla(ESCENARIOS)
            cuerpo += tabla([["Mes", "Oficinas", "Cobros", "Pagos", "Caja final"]] + [
                [str(m["mes"]), str(m["oficinas"]), eur(m["cobros"]), eur(m["pagos"]), eur(m["final"])] for m in BASE])

    def estilo(ident, nombre, tam, color, extra="", antes=0, despues=120):
        return (f'<w:style w:type="paragraph" w:styleId="{ident}"><w:name w:val="{nombre}"/>'
                f'<w:pPr><w:spacing w:before="{antes}" w:after="{despues}"/></w:pPr>'
                f'<w:rPr>{extra}<w:color w:val="{color}"/><w:sz w:val="{tam}"/></w:rPr></w:style>')

    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    estilos = (f'<w:styles {w}><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>'
               '<w:sz w:val="22"/><w:lang w:val="es-ES"/></w:rPr></w:rPrDefault></w:docDefaults>'
               '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/>'
               '<w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:style>'
               + estilo("Title", "Title", 44, "1E293B", "<w:b/>")
               + estilo("Heading1", "heading 1", 28, "B45309", "<w:b/>", antes=280)
               + estilo("Aviso", "Aviso", 20, "B91C1C", "<w:b/>")
               + estilo("Celda", "Celda", 19, "1E293B", antes=40, despues=40) + "</w:styles>")
    doc = (f'<w:document {w}><w:body>{cuerpo}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
           '<w:pgMar w:top="1300" w:right="1440" w:bottom="1300" w:left="1440" w:header="700" w:footer="700" '
           'w:gutter="0"/></w:sectPr></w:body></w:document>')
    return _zip({
        "[Content_Types].xml": _tipos({"word/document.xml": "wordprocessingml.document.main",
                                       "word/styles.xml": "wordprocessingml.styles"}),
        "_rels/.rels": _relaciones([("officeDocument", "word/document.xml")]),
        "word/document.xml": doc,
        "word/_rels/document.xml.rels": _relaciones([("styles", "styles.xml")]),
        "word/styles.xml": estilos,
    })


def crear_excel() -> bytes:
    """Dos hojas. El flujo son fórmulas que leen los supuestos: al cambiarlos, se recalcula."""
    TEXTO, CABECERA, AVISADO, EUROS, PCT, NUM = range(6)

    def celda(ref, valor, estilo=TEXTO, formula=None):
        if formula:
            return f'<c r="{ref}" s="{estilo}"><f>{escape(formula)}</f><v>{valor}</v></c>'
        if isinstance(valor, str):
            return f'<c r="{ref}" s="{estilo}" t="inlineStr"><is><t>{escape(valor)}</t></is></c>'
        return f'<c r="{ref}" s="{estilo}"><v>{valor}</v></c>'

    def hoja(filas, anchos):
        cols = "".join(f'<col min="{i}" max="{i}" width="{a}" customWidth="1"/>' for i, a in enumerate(anchos, 1))
        datos = "".join(f'<row r="{n}">{"".join(cs)}</row>' for n, cs in filas)
        return (f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                f"<cols>{cols}</cols><sheetData>{datos}</sheetData></worksheet>")

    # Supuestos: B4:B12 en el orden de SUPUESTOS; altas base en E4:E15.
    titulos = {1: [celda("A1", f"{EMPRESA}: supuestos", CABECERA)], 2: [celda("A2", "EJEMPLO. " + AVISO, AVISADO)],
               3: [celda("A3", "Supuesto", CABECERA), celda("B3", "Valor", CABECERA),
                   celda("D3", "Mes", CABECERA), celda("E3", "Altas previstas", CABECERA)]}
    for i in range(12):
        fila = []
        if i < len(SUPUESTOS):
            nombre, valor = SUPUESTOS[i]
            formato = PCT if "%" in nombre else EUROS if "€" in nombre else TEXTO
            fila = [celda(f"A{i + 4}", nombre), celda(f"B{i + 4}", valor, formato)]
        titulos[i + 4] = fila + [celda(f"D{i + 4}", i + 1), celda(f"E{i + 4}", ALTAS[i])]
    supuestos = hoja(sorted(titulos.items()), [42, 14, 4, 8, 16])

    cab = ["Mes", "Altas", "Bajas", "Oficinas", "Caja inicial", "Cobros", "Pagos", "Caja final"]
    filas = [(1, [celda("A1", "Flujo de caja mensual (€, sin IVA ni impuestos)", CABECERA)]),
             (2, [celda("A2", "EJEMPLO. " + AVISO, AVISADO)]),
             (3, [celda(f"{'ABCDEFGH'[i]}3", c, CABECERA) for i, c in enumerate(cab)])]
    for m in BASE:
        n = m["mes"] + 3
        previas, inicial = (f"D{n - 1}", f"H{n - 1}") if n > 4 else ("0", "Supuestos!$B$4")
        inversion = "+Supuestos!$B$5" if n == 4 else ""
        filas.append((n, [
            celda(f"A{n}", m["mes"]),
            celda(f"B{n}", m["altas"], NUM, f"ROUND(Supuestos!E{n}*Supuestos!$B$12,0)"),
            celda(f"C{n}", m["bajas"], NUM, f"ROUND({previas}*Supuestos!$B$11,0)"),
            celda(f"D{n}", m["oficinas"], NUM, f"{previas}+B{n}-C{n}"),
            celda(f"E{n}", m["inicial"], EUROS, inicial),
            celda(f"F{n}", m["cobros"], EUROS, f"D{n}*Supuestos!$B$6+B{n}*Supuestos!$B$8"),
            celda(f"G{n}", m["pagos"], EUROS,
                  f"D{n}*Supuestos!$B$7+B{n}*Supuestos!$B$9+Supuestos!$B$10{inversion}"),
            celda(f"H{n}", m["final"], EUROS, f"E{n}+F{n}-G{n}"),
        ]))
    filas.append((17, [celda("A17", "Caja mínima", CABECERA),
                       celda("H17", MINIMO["final"], EUROS, "MIN(H4:H15)")]))
    flujo = hoja(filas, [14, 9, 9, 11, 14, 14, 14, 14])

    s = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    estilos = (f'<styleSheet xmlns="{s}"><numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0\\ &quot;€&quot;"/></numFmts>'
               '<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font>'
               '<font><b/><sz val="11"/><color rgb="FFB45309"/><name val="Calibri"/></font>'
               '<font><b/><sz val="10"/><color rgb="FFB91C1C"/><name val="Calibri"/></font></fonts>'
               '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
               '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
               '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="6">'
               + "".join(f'<xf numFmtId="{fmt}" fontId="{f}" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1"/>'
                         for fmt, f in ((0, 0), (0, 1), (0, 2), (164, 0), (9, 0), (1, 0))) + "</cellXfs></styleSheet>")
    libro = (f'<workbook xmlns="{s}" xmlns:r="{_REL}"><sheets><sheet name="Supuestos" sheetId="1" r:id="rId1"/>'
             '<sheet name="Flujo" sheetId="2" r:id="rId2"/></sheets><calcPr calcId="0" fullCalcOnLoad="1"/></workbook>')
    return _zip({
        "[Content_Types].xml": _tipos({"xl/workbook.xml": "spreadsheetml.sheet.main",
                                       "xl/worksheets/sheet1.xml": "spreadsheetml.worksheet",
                                       "xl/worksheets/sheet2.xml": "spreadsheetml.worksheet",
                                       "xl/styles.xml": "spreadsheetml.styles"}),
        "_rels/.rels": _relaciones([("officeDocument", "xl/workbook.xml")]),
        "xl/workbook.xml": libro,
        "xl/_rels/workbook.xml.rels": _relaciones([("worksheet", "worksheets/sheet1.xml"),
                                                   ("worksheet", "worksheets/sheet2.xml"), ("styles", "styles.xml")]),
        "xl/worksheets/sheet1.xml": supuestos,
        "xl/worksheets/sheet2.xml": flujo,
        "xl/styles.xml": estilos,
    })


ARCHIVOS = {
    "plan": ("EJEMPLO-Plan-de-empresa-Brotes-Nimbo.docx", crear_word),
    "modelo": ("EJEMPLO-Modelo-financiero-Brotes-Nimbo.xlsx", crear_excel),
}

# ── Respuestas ────────────────────────────────────────────────────────────────
SUGERENCIAS = [
    ("✅ Validar la idea", "¿Es buena idea Brotes Nimbo? Dime los riesgos"),
    ("📝 Plan de empresa", "Prepara el plan de empresa en Word"),
    ("📊 Modelo financiero", "Hazme el modelo financiero en Excel"),
    ("🎯 Primeros clientes", "¿Cómo consigo los primeros clientes?"),
    ("🏛️ Ayudas públicas", "¿Qué ayudas públicas podría pedir?"),
]

VALIDAR = f"""## ¿Tiene sentido {EMPRESA}?

**Mi veredicto: merece una prueba pequeña antes de invertir.** La cuota recurrente es atractiva, pero todo depende de que las oficinas se queden.

| | Lo que juega a favor | Lo que puede fallar |
|---|---|---|
| **Cliente** | Es un gasto pequeño y fácil de aprobar | Es prescindible: se corta en el primer recorte |
| **Ingresos** | {MARGEN} € de margen al mes por oficina | Hacen falta {EQUILIBRIO} oficinas para cubrir los costes fijos |
| **Operación** | Rutas por zonas | Cada visita cuesta tiempo |

**Qué probaría primero**
1. Entrevistar a 15 responsables de oficina.
2. Pedir una señal a 10 de ellas. Si no pagan ahora, el interés no cuenta.
3. Cronometrar las primeras 20 visitas."""

PLAN_CHAT = f"""## Plan de empresa listo

He preparado el plan de **{EMPRESA}** en Word, con siete apartados y las tablas financieras.

- **Modelo:** huertos para oficinas por 39 € al mes, con mantenimiento incluido.
- **Punto de equilibrio:** {EQUILIBRIO} oficinas activas.
- **Caja mínima:** {eur(MINIMO['final'])} en el mes {MINIMO['mes']}, partiendo de 30.000 €.
- **Cobros por encima de los pagos:** desde el mes {POSITIVO}.

{_tabla_md(ESCENARIOS)}

**Pendiente de comprobar:** todas las cifras son supuestos. La más delicada es el 4 % de bajas mensuales."""

MODELO_CHAT = f"""## Modelo financiero listo

El Excel tiene dos hojas: **Supuestos** (lo que puedes cambiar) y **Flujo** (12 meses con fórmulas).

{_tabla_md(ESCENARIOS)}

**Comprobado:** en los 12 meses, caja inicial + cobros − pagos = caja final.

Para ver otro escenario, cambia el «Factor de altas» en la hoja Supuestos: 0,8 es el pesimista y 1,2 el optimista."""

MODELO_NO = """De acuerdo, no creo el Excel. Te dejo el resumen aquí:

""" + _tabla_md(ESCENARIOS)

CAPTACION = f"""## Los primeros clientes de {EMPRESA}

Empezaría por **una sola ciudad** y oficinas de 10 a 50 personas, donde decide una persona.

1. **Semanas 1 y 2:** visitar 30 oficinas con una planta de muestra y una oferta de una página.
2. **Semanas 3 y 4:** instalar 5 pruebas pagadas y hacer fotos del resultado.
3. **Mes 2:** proponer a un espacio compartido un huerto en su zona común a cambio de presentarnos a sus empresas.
4. **Desde el mes 3:** un mes gratis por cada oficina recomendada que se quede.

**Qué medir:** visitas que acaban en prueba, pruebas que pasan a cuota y bajas a los 90 días."""

AYUDAS = """## Ayudas públicas

En el modo demo **no busco en internet**, así que no te doy importes ni plazos: cambian a menudo y podrían ser falsos.

Con tu clave, NeoEnterprise consulta las fuentes oficiales y entrega cada ayuda así:

| Dato | Qué incluye |
|---|---|
| **Programa y organismo** | Con el enlace oficial |
| **Tipo** | Subvención, préstamo o garantía |
| **Estado** | 🟢 Abierta · 🟡 Próximamente · 🔴 Cerrada |
| **Requisitos** | Los principales y los que te faltan |

Fuentes que revisa: ENISA, CDTI, Red.es, ICO, agencias autonómicas y programas europeos."""

SALUDO = f"""¡Hola de nuevo! La última vez dejamos **{EMPRESA}** en fase de validación, con la cuota fijada en 39 € al mes. El siguiente paso era entrevistar a 15 responsables de oficina.

¿Seguimos con el plan de empresa o prefieres ver antes los números?"""

FUSION = f"""## Fusión de las dos conversaciones

**Proyecto:** {EMPRESA}, huertos para oficinas con mantenimiento por cuota mensual.

**Coinciden en:** empezar en una sola ciudad y cobrar desde la primera prueba.

**Se diferencian en el orden:**
- Una prioriza entrevistar y pedir señales antes de invertir.
- La otra propone visitar oficinas con una planta de muestra desde el principio.

**Lo mejor de ambas:** aprovechar la visita con la muestra para hacer la entrevista y pedir la señal.

**Siguientes pasos**
1. Preparar la muestra y una oferta de una página.
2. Visitar 30 oficinas y pedir 10 señales.
3. Instalar 5 pruebas pagadas y medir las bajas.

¿Por dónde quieres seguir?"""

OTRA = f"""Estás en el **modo demo**: aquí no hay ninguna IA pensando, solo respuestas preparadas sobre una empresa ficticia, {EMPRESA}.

Para tu pregunta no tengo una. Prueba los botones que hay encima del cuadro de texto: validar la idea, plan de empresa, modelo financiero, primeros clientes o ayudas.

Para preguntar por tu propio proyecto, arranca la app normal con `python server.py` y tu clave."""


def memoria() -> dict:
    hoy = datetime.date.today().isoformat()
    return {
        "ultima_actualizacion": hoy,
        "proyectos": [{
            "nombre": f"{EMPRESA} (empresa ficticia)", "sector": "Bienestar en oficinas",
            "descripcion_breve": "Huertos para oficinas con mantenimiento por cuota mensual.",
            "fase_actual": "Validación", "archivos_generados": [],
            "decisiones_clave": ["Cuota de 39 € al mes, sin permanencia", "Empezar en una sola ciudad"],
            "proximos_pasos": ["Entrevistar a 15 responsables de oficina"], "ultima_sesion": hoy,
        }],
        "preferencias": {"nivel_detalle": "alto", "formato_preferido": "profesional"},
    }
