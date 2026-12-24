"""Ejecutar desde la raíz. Cada grupo se comprueba aunque otro falle."""
import subprocess
import sys

py = sys.executable
grupos = [
    (".", [py, "tests/catalogo.py"]),
    (".", [py, "tests/automatizaciones.py"]),
    (".", ["node", "tests/herramientas.cjs"]),
    (".", ["node", "herramientas/pruebas.cjs"]),
    (".", [py, "tests/skills.py"]),
    ("proyectos/neoenterprise", [py, "-m", "unittest", "test_presupuesto", "test_documentos"]),
    ("proyectos/neochat", [py, "pruebas.py"]),
    (".", ["node", "tests/navegador.cjs"]),
]
fallos = []
for carpeta, orden in grupos:
    if subprocess.run(orden, cwd=carpeta, check=False).returncode:
        fallos.append(orden[-1])
if fallos:
    sys.exit("Fallaron los grupos: " + ", ".join(fallos))
