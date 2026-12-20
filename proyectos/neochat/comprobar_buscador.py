# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
comprobar_buscador.py: mide con tus keys si el buscador de mensajes antiguos acierta.

Hace 30 preguntas sobre un chat inventado: con otras palabras, con palabras que engañan, sobre
datos que cambiaron y sobre cosas que no están. Usa el mismo código que la app.
Cuesta menos de 0,05 $ por proveedor, y pregunta antes de gastar.

Uso:  python comprobar_buscador.py
"""

import sys

import ayudantes
import buscador
import config
import conversar
import modelos

CHAT = [
    ("¿Qué horno me compro?", "Para tu cocina elegiría el Balay 3HB, unos 389 euros, con limpieza por agua."),
    ("El cumpleaños de Marta es el 14 de mayo y es alérgica a los frutos secos", "Anotado. Evita tartas con almendra; la de limón es segura."),
    ("Estoy montando una tienda online de velas artesanas", "Empezaría con tres productos: lavanda, higo y cedro."),
    ("¿A cuánto vendo la vela grande?", "Si te cuesta 6,20 euros, véndela a 18,50 para tener un margen del 60 %."),
    ("Mi proveedor de cera tarda 12 días en enviar", "Pide con tres semanas de antelación en Navidad."),
    ("Me molesta la rodilla al correr", "Baja a 15 km semanales y refuerza el glúteo."),
    ("Quiero ir a Japón en otoño", "Mejor del 5 al 20 de noviembre: Tokio, Kanazawa y Kioto."),
    ("¿Cuánto costaría el viaje para dos?", "Alrededor de 4.800 euros: vuelos 1.700, hoteles 1.900 y el resto comida y trenes."),
    ("¿Me recomiendas un libro de economía?", "Pensar rápido, pensar despacio, de Daniel Kahneman."),
    ("Mi perro Toby come demasiado rápido", "Usa un comedero antivoracidad y divide la ración en tres tomas."),
    ("Necesito un nombre para la tienda", "Me quedaría con Lumbre Lenta."),
    ("La reunión con el banco es el martes a las 10:30 con Elena Prieto", "Lleva la previsión de caja."),
    ("¿Qué préstamo pido?", "Pediría 15.000 euros a 5 años; la cuota rondaría 290 euros."),
    ("Quiero aprender guitarra", "Empieza con mi menor, sol y re, 20 minutos al día."),
    ("Mi contrato de alquiler acaba en marzo", "Avisa al casero antes del 31 de enero."),
    ("La reunión con Elena Prieto se ha movido al jueves a las 12:00", "Entendido, jueves a las 12:00."),
]
# (pregunta, turno donde está la respuesta; None si no hay nada que encontrar)
QUESTIONS = [
    ("¿cuánto dinero me prestan?", 12), ("¿qué electrodoméstico me aconsejaste?", 0), ("¿con qué notas empezaba en las seis cuerdas?", 13),
    ("gastos de las vacaciones", 7), ("¿cuándo tengo que decir que dejo el piso?", 14), ("¿qué aromas íbamos a vender?", 2),
    ("¿qué postre puede comer mi amiga sin peligro?", 1), ("¿cómo evito que la mascota engulla?", 9), ("¿cómo se iba a llamar el negocio?", 10),
    ("¿qué lectura me sugeriste?", 8), ("¿cuánto ejercicio podía hacer con la pierna así?", 5), ("¿con cuánta antelación encargo el material?", 4),
    ("¿qué ganancia me deja el producto grande?", 3), ("¿qué ciudades asiáticas visitaba?", 6), ("¿cuánto pagaría al mes al banco?", 12),
    ("¿cuándo es al final la cita con Elena?", 15), ("¿cuánto costaba el horno?", 0), ("¿a qué día cae el cumpleaños de Marta?", 1),
    # Comparten palabras con el chat, pero hablan de otra cosa
    ("¿de qué madera hago un banco para el jardín?", None), ("¿cómo funciona un horno solar?", None), ("¿qué significa «vela» en náutica?", None),
    ("¿quién inventó la guitarra eléctrica?", None), ("traduce al inglés: buenos días", None), ("¿cuántos kilómetros mide una maratón?", None),
    # No tienen nada que ver o no están
    ("escribe un poema sobre el mar", None), ("explícame la relatividad", None), ("¿cuál es la capital de Perú?", None),
    ("¿qué coche me recomendaste?", None), ("¿cuál era mi número de zapato?", None), ("hazme una lista de la compra", None),
]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    keys = {p: config.load_key(p) for p in conversar.ENGINES}
    if not any(keys.values()):
        print("Falta una API key. Abre NeoChat y pégala en Ajustes.")
        return 1
    if input("Cuesta menos de 0,05 $ por proveedor. ¿Continuar? [s/N] ").strip().lower() not in ("s", "si", "sí"):
        print("Cancelado. No se ha gastado nada.")
        return 0
    chunks = buscador.cut([{"who": who, "message": 2 * i + j, "text": text} for i, turn in enumerate(CHAT)
                           for j, (who, text) in enumerate(zip(("usuario", "asistente"), turn))])
    for p, key in keys.items():
        if not key:
            continue
        client, good, quiet, spent = conversar.ENGINES[p].make_client(key), 0, 0, 0.0
        for question, turn in QUESTIONS:
            try:
                found, cost = ayudantes.find(conversar.ENGINES[p], client, modelos.HELPERS[p], chunks, [], question)
            except Exception as exc:
                print(f"  ERROR en «{question}»: {type(exc).__name__}: {exc}")
                continue
            spent += cost
            turns = [c["message"] // 2 for c in found]
            ok = turn in turns if turn is not None else not turns
            good, quiet = good + (ok and turn is not None), quiet + (ok and turn is None)
            if not ok:
                print(f"  FALLO: «{question}» -> {[c['quote'] for c in found] or 'nada'}")
        wanted = sum(t is not None for _, t in QUESTIONS)
        print(f"{conversar.NAMES[p]}: encuentra {good} de {wanted}; no inventa en {quiet} de {len(QUESTIONS) - wanted}; {spent:.4f} $")
    return 0


if __name__ == "__main__":
    sys.exit(main())
