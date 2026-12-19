# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
buscador.py: encuentra en la parte comprimida de un chat los fragmentos que hacen falta ahora.

Adapta a conversaciones el buscador del mapa Supernova de NEOSKILLS:
  1. Corta los mensajes antiguos en fragmentos.
  2. Puntúa los que comparten palabras con tu mensaje; las palabras raras valen más (BM25).
  3. Propaga parte de la puntuación a sus vecinos: una pregunta lleva a su respuesta.
Funciona en tu ordenador, sin internet y sin coste. Busca por palabras, no por significado.
"""

import math
import re
import unicodedata
from collections import Counter

CHUNK = 900            # caracteres por fragmento, más o menos
MAX_FOUND = 4          # fragmentos por mensaje, como máximo
SPREAD = 0.35          # parte de la puntuación que pasa a los vecinos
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
    for end in ("aciones", "acion", "amiento", "imiento", "amente", "mente", "ando", "iendo", "aron", "ieron", "ados", "ado", "ido",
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


def search(sources: list, query: str, hint: str = "", max_chars: int = 6000) -> list:
    """Los fragmentos útiles, en el orden de la conversación.

    sources: [{"who", "message", "text"}], en orden; "message" es el número de mensaje.
    hint: tu mensaje anterior, con menos peso: ayuda con preguntas como «¿y cuánto costaba?».
    """
    asked = {w: 1.0 for w in words(query)}
    if not asked:
        return []                        # «gracias», «sigue»: no hay nada que buscar
    for w in words(hint):
        asked.setdefault(w, 0.3)
    chunks = [{**s, "text": part, "part": i} for s in sources for i, part in enumerate(split(s["text"]))]
    if not chunks:
        return []
    counts = [Counter(words(c["text"])) for c in chunks]
    sizes = [sum(c.values()) for c in counts]
    average = sum(sizes) / len(sizes) or 1
    in_chunks = Counter(w for c in counts for w in c)

    score, direct = [], 0.0
    for count, size in zip(counts, sizes):
        total = own = 0.0
        for w, weight in asked.items():
            n = count.get(w, 0)
            if n:
                rare = math.log(1 + (len(chunks) - in_chunks[w] + 0.5) / (in_chunks[w] + 0.5))
                points = weight * rare * n * (K1 + 1) / (n + K1 * (1 - B + B * size / average))
                total += points
                own += points if weight == 1.0 else 0
        score.append(total)
        direct = max(direct, own)
    best = max(score)
    # Una coincidencia débil, o solo con el mensaje anterior, metería ruido y costaría dinero.
    if direct < 1.0:
        return []

    spread = list(score)
    for i, value in enumerate(score):
        for j in (i - 1, i + 1):
            if 0 <= j < len(chunks) and abs(chunks[j]["message"] - chunks[i]["message"]) <= 1:
                spread[j] += value * SPREAD
    order = sorted((i for i in range(len(chunks)) if spread[i] >= best * 0.4), key=lambda i: -spread[i])
    chosen, used = [], 0
    for i in order:
        size = len(chunks[i]["text"])
        if len(chosen) < MAX_FOUND and used + size <= max_chars:
            chosen.append(i)
            used += size
    return [chunks[i] for i in sorted(chosen)]
