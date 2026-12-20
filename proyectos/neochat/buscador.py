# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
buscador.py: recupera de la parte comprimida de un chat los fragmentos que hacen falta ahora.

  1. Corta los mensajes antiguos en fragmentos.
  2. Un modelo barato los lee y elige los que sirven por su significado (ayudantes.find).
  3. Por cada uno debe copiar una cita literal. Aquí se comprueba que esa cita existe en el
     fragmento; si no, se descarta. Lo que se envía es siempre tu texto guardado, nunca lo
     que haya escrito el modelo.
Si el modelo no responde, busca por palabras con un criterio estricto y la página lo avisa.
"""

import math
import re
import unicodedata
from collections import Counter

CHUNK = 900            # caracteres por fragmento, más o menos
MAX_FOUND = 4          # fragmentos por mensaje, como máximo
K1, B = 1.3, 0.6

_STOP = set("""a al algo alguna alguno ante antes asi aun aunque bien cada como con contra cosa cual cuales cuando cuanta
cuantas cuanto cuantos cual de del desde donde dos e el ella ellas ellos en entre era eran es esa ese eso esta estan este esto
estos estas estaba fue fueron gracias ha habia habiamos hace hacer han hay he hemos hola la las le les lo los mas me mi mis mucho
muy nada ni no nos nosotros o os otra otro para pero poco por porque pues puede puedes puedo que quien quiero se sea ser si sido
sin sobre solo son soy su sus tambien tan te tengo tiene tienen todo todos tu tus un una unas uno unos usted vale ver y ya yo dijiste
dije dijimos dime recuerda recuerdas recuerdame seria sigue ok perfecto ahora luego entonces
the a an and or of to in on for with is are was were be been it its this that these those you your i my me we our he she they
what which who how when where why do does did can could would should please thanks have has had not but if so as at by from about
just more very will there their them then than also tell remember said""".split())


def words(text: str) -> list:
    """Palabras sin acentos ni terminaciones, para que «precios» encuentre «precio»."""
    plain = unicodedata.normalize("NFKD", text.lower())
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    out = []
    for w in re.findall(r"[a-z0-9]+(?:[.,][0-9]+)*", plain):
        if w in _STOP or (len(w) < 2 and not w.isdigit()):
            continue
        out.append(w if any(c.isdigit() for c in w) else _stem(w))
    return out


def _stem(w: str) -> str:
    if len(w) > 4 and w.endswith("es") and w[-3] not in "aeiou":
        w = w[:-2]
    elif len(w) > 3 and w.endswith("s"):
        w = w[:-1]
    for end in ("abamos", "iamos", "aban", "aba", "ian", "ia", "aciones", "acion", "amiento", "imiento", "amente", "mente", "ando", "iendo", "aron", "ieron", "ados", "ado", "ido",
                "ada", "ida", "ar", "er", "ir"):
        if w.endswith(end) and len(w) - len(end) >= 4:
            return w[: -len(end)]
    return w[:-1] if len(w) > 4 and w[-1] in "aeo" else w


def split(text: str) -> list:
    """Corta por párrafos; si uno es enorme, por frases o palabras."""
    parts = []
    for block in re.split(r"\n\s*\n", text):
        while len(block) > CHUNK * 1.5:
            cut = max(block.rfind("\n", 0, CHUNK), block.rfind(". ", 0, CHUNK) + 1, 0)
            cut = cut if cut > CHUNK // 3 else (block.rfind(" ", 0, CHUNK) if " " in block[CHUNK // 3:CHUNK] else CHUNK)
            parts.append(block[:cut])
            block = block[cut:]
        parts.append(block)
    out = []
    for p in (p.strip() for p in parts):
        if p and out and len(out[-1]) + len(p) < CHUNK:
            out[-1] += "\n\n" + p
        elif p:
            out.append(p)
    return out


def cut(sources: list) -> list:
    """Los fragmentos de la parte comprimida, en orden. sources: [{"who", "message", "text"}]."""
    return [{**s, "text": part} for s in sources for part in split(s["text"])]


def rank(chunks: list, query: str) -> list:
    """Por cada fragmento, (puntos, parte de tus palabras que contiene)."""
    asked = set(words(query))
    counts = [Counter(words(c["text"])) for c in chunks]
    sizes = [sum(c.values()) for c in counts]
    average = sum(sizes) / max(len(sizes), 1) or 1
    in_chunks = Counter(w for c in counts for w in c)
    out = []
    for count, size in zip(counts, sizes):
        points, matched = 0.0, 0
        for w in asked:
            n = count.get(w, 0)
            if n:
                matched += 1
                rare = math.log(1 + (len(chunks) - in_chunks[w] + 0.5) / (in_chunks[w] + 0.5))
                points += rare * n * (K1 + 1) / (n + K1 * (1 - B + B * size / average))
        out.append((points, matched / len(asked) if asked else 0))
    return out


def nothing_to_search(query: str) -> bool:
    """«gracias», «sigue»: ni preguntan nada ni tienen palabras con contenido."""
    return "?" not in query and not words(query)


def readable(chunks: list, query: str, max_chars: int) -> list:
    """Si lo antiguo es larguísimo, lo que más se parece a tu mensaje y lo más reciente."""
    if sum(len(c["text"]) for c in chunks) <= max_chars:
        return chunks
    points = rank(chunks, query)
    keep, used = [], 0
    for i in sorted(range(len(chunks)), key=lambda i: (-points[i][0], -i)):
        if used + len(chunks[i]["text"]) <= max_chars:
            keep.append(i)
            used += len(chunks[i]["text"])
    return [chunks[i] for i in sorted(keep)]


def _plain(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return " ".join(re.findall(r"[^\W_]+", "".join(c for c in text if not unicodedata.combining(c))))


def quoted(chunk: dict, quote: str) -> bool:
    """¿La cita está de verdad en el fragmento? Solo se perdonan mayúsculas, acentos y signos."""
    q = _plain(quote)
    return len(q) >= 4 and f" {q} " in f" {_plain(chunk['text'])} "


def fit(found: list, max_chars: int) -> list:
    """Los primeros que quepan, devueltos en el orden de la conversación."""
    out, used = [], 0
    for c in found[:MAX_FOUND]:
        if used + len(c["text"]) <= max_chars:
            out.append(c)
            used += len(c["text"])
    return sorted(out, key=lambda c: c["message"])


def by_words(chunks: list, query: str) -> list:
    """Plan B, si el modelo no responde: exige la mayoría de tus palabras, nunca una suelta."""
    points = rank(chunks, query)
    best = max((p for p, _ in points), default=0)
    good = [i for i, (p, share) in enumerate(points) if p >= max(1.0, best * 0.5) and share > 0.5]
    return [{**chunks[i], "by": "palabras"} for i in sorted(good, key=lambda i: -points[i][0])]
