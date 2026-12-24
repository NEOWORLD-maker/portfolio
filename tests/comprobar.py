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
    ("proyectos/neoenterprise", [py, "-m", "unittest", "test_presupuesto", "test_documentos", "test_demo"]),
    ("proyectos/neoenterprise-claude", [py, "-m", "unittest", "test_servidor", "test_documentos"]),
    ("proyectos/neochat", [py, "pruebas.py"]),
    ("proyectos/neochat", [py, "-m", "unittest", "test_demo", "test_limites"]),
    (".", ["node", "tests/navegador.cjs"]),
    (".", ["node", "proyectos/neoretail/pruebas.cjs"]),
    (".", ["node", "proyectos/neoenterprise/pruebas.cjs"]),
]
fallos = []
for carpeta, orden in grupos:
    if subprocess.run(orden, cwd=carpeta, check=False).returncode:
        fallos.append(f"{carpeta}: {' '.join(orden[1:])}")
if fallos:
    sys.exit("Fallaron los grupos: " + ", ".join(fallos))
