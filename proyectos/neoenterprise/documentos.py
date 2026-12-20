"""Comprobaciones estructurales de los documentos generados, sin ejecutar su contenido."""
from pathlib import Path
from zipfile import BadZipFile, ZipFile

PARTES = {".xlsx": "xl/workbook.xml", ".docx": "word/document.xml", ".pptx": "ppt/presentation.xml"}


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
            f.seek(max(0, tam - 1024))
            if b"%PDF-" not in inicio or b"%%EOF" not in f.read():
                return "El PDF parece incompleto."
    return None
