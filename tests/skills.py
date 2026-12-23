"""Cobertura de casos y catálogo web. No mide la calidad del modelo."""
import json
from pathlib import Path

web = Path("index.html").read_text(encoding="utf-8")
catalogo = json.loads(web.split("const catalogo=", 1)[1].split(";\n", 1)[0])
rutas = [fila[3] for fila in catalogo]
assert len(rutas) == len(set(rutas))
for ruta in rutas:
    assert Path(ruta).exists(), ruta
casos = Path("skills/evaluacion.md").read_text(encoding="utf-8")
for p in Path("skills").rglob("SKILL.md"):
    assert p.as_posix() in rutas, p
    assert "antes de entregar" in p.read_text(encoding="utf-8").lower(), p
    assert casos.count(f"]({p.relative_to('skills').as_posix()})") == 1, p
for p in Path("herramientas").glob("*/index.html"):
    assert p.as_posix() in rutas, p
print("OK cobertura de casos y enlaces web")
