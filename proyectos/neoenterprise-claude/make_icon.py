# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
make_icon.py — Genera neoenterprise.ico con el emblema hexagonal de la marca.
Ejecutar una sola vez:  python make_icon.py
"""

import math
import os

from PIL import Image, ImageDraw

import config

NAVY = (30, 41, 59, 255)        # #1E293B
AMBER = (245, 158, 11, 255)     # #F59E0B
WHITE = (255, 255, 255, 255)

SIZES = [16, 24, 32, 48, 64, 128, 256]
RENDER = 1024  # se dibuja grande y se reduce, para bordes suaves


def hexagon(cx, cy, r):
    """Hexagono con vertice apuntando arriba."""
    return [
        (cx + r * math.sin(math.radians(60 * i)),
         cy - r * math.cos(math.radians(60 * i)))
        for i in range(6)
    ]


def build() -> Image.Image:
    img = Image.new("RGBA", (RENDER, RENDER), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = RENDER / 2

    d.polygon(hexagon(c, c, RENDER * 0.47), fill=NAVY)
    d.polygon(hexagon(c, c, RENDER * 0.36), fill=WHITE)

    # Trazo de la "N"
    w = RENDER * 0.075
    top, bot = RENDER * 0.34, RENDER * 0.66
    left, right = RENDER * 0.38, RENDER * 0.62
    d.line([(left, bot), (left, top)], fill=NAVY, width=int(w))
    d.line([(left, top), (right, bot)], fill=NAVY, width=int(w))
    d.line([(right, bot), (right, top)], fill=NAVY, width=int(w))

    # Vertice superior ambar (sello de la marca)
    d.polygon(
        [(c, RENDER * 0.03), (RENDER * 0.605, RENDER * 0.20), (RENDER * 0.395, RENDER * 0.20)],
        fill=AMBER,
    )
    return img


def main():
    path = os.path.join(config.BASE_DIR, "neoenterprise.ico")
    build().save(path, format="ICO", sizes=[(s, s) for s in SIZES])
    print(f"Icono creado: {path}")


if __name__ == "__main__":
    main()
