from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from documentos import comprobar, PARTES


class Documentos(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.ruta = Path(carpeta.name)

    def test_office(self):
        for extension, parte in PARTES.items():
            with self.subTest(extension=extension):
                archivo = self.ruta / ("ejemplo" + extension)
                archivo.write_bytes(b"truncado")
                self.assertTrue(comprobar(archivo))
                with ZipFile(archivo, "w") as z:
                    z.writestr("[Content_Types].xml", "<Types/>")
                self.assertTrue(comprobar(archivo))
                with ZipFile(archivo, "a") as z:
                    z.writestr(parte, "<root/>")
                self.assertIsNone(comprobar(archivo))

    def test_pdf(self):
        archivo = self.ruta / "ejemplo.pdf"
        for contenido in (b"", b"%PDF-1.7", b"texto"):
            archivo.write_bytes(contenido)
            self.assertTrue(comprobar(archivo))
        archivo.write_bytes(b"%PDF-1.7\n%%EOF")
        self.assertIsNone(comprobar(archivo))

    def test_pdf_relleno(self):
        archivo = self.ruta / "relleno.pdf"
        for cantidad in (1025, 4094, 16384):
            relleno = b" " * cantidad
            archivo.write_bytes(b"%PDF-1.7\n%%EOF" + relleno)
            self.assertIsNone(comprobar(archivo))
            archivo.write_bytes(b"%PDF-1.7\n" + relleno)
            self.assertTrue(comprobar(archivo))
