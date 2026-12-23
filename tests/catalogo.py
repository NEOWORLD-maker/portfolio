"""Comprueba el catálogo y los enlaces locales desde la raíz del repositorio."""
from pathlib import Path
import re

indice = Path("skills/README.md").read_text(encoding="utf-8")
rutas = re.findall(r"\]\(([^)]+SKILL\.md)\)", indice)
disco = {p.relative_to("skills").as_posix() for p in Path("skills").rglob("SKILL.md")}
assert rutas and len(rutas) == len(set(rutas)), "Catálogo vacío o con duplicados"
assert disco == set(rutas), disco.symmetric_difference(rutas)
herramientas = set()
for ruta in rutas:
    fichero = Path("skills") / ruta
    texto = fichero.read_text(encoding="utf-8")
    nombre = re.search(r"^name:\s*(.+)$", texto, re.M)
    assert nombre and nombre[1].strip().strip('"') == fichero.parent.name, ruta
    for enlace in re.findall(r"\]\(([^)]+herramientas/[^)]+index\.html)\)", texto):
        destino = (fichero.parent / enlace).resolve()
        assert destino.is_file(), ruta
        herramientas.add(destino)
paginas = {p.resolve() for p in Path("herramientas").glob("*/index.html")}
assert paginas and herramientas == paginas, paginas ^ herramientas
print(f"{len(rutas)} skills y {len(herramientas)} herramientas enlazadas")
