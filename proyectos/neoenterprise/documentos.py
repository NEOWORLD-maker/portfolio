"""Comprobaciones estructurales de los documentos generados, sin ejecutar su contenido."""
from pathlib import Path
from zipfile import BadZipFile, ZipFile

PARTES = {".xlsx": "xl/workbook.xml", ".docx": "word/document.xml", ".pptx": "ppt/presentation.xml"}


def _fin_pdf(f, tam):
    # Ignora el relleno en bloques de tamaño fijo, incluso si supera 1 KiB.
    while tam:
        inicio = max(0, tam - 4096)
        f.seek(inicio)
        bloque = f.read(tam - inicio).rstrip(b"\x00\t\n\f\r ")
        if bloque:
            fin = inicio + len(bloque)
            f.seek(max(0, fin - 1024))
            return b"%%EOF" in f.read(min(fin, 1024))
        tam = inicio
    return False


def comprobar(ruta):
    """Devuelve el problema si se detecta una descarga vacía, truncada o de tipo incorrecto."""
    archivo = Path(ruta)
    tipo = archivo.suffix.lower()
    tam = archivo.stat().st_size
    if not tam:
        return "El archivo está vacío."
    if tipo in PARTES:
        try:
            with ZipFile(archivo) as paquete:
                for nombre in ("[Content_Types].xml", PARTES[tipo]):
                    if not paquete.getinfo(nombre).file_size:
                        return "El documento contiene una parte esencial vacía."
        except (BadZipFile, KeyError):
            return "Documento de Office incompleto o de formato incorrecto."
    elif tipo == ".pdf":
        with archivo.open("rb") as f:
            inicio = f.read(1024)
            if b"%PDF-" not in inicio or not _fin_pdf(f, tam):
                return "El PDF parece incompleto."
    return None
