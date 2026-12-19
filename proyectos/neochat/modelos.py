# Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
# https://github.com/NEOWORLD-maker/portfolio
"""
modelos.py: qué modelos hay, para qué sirve cada uno y cuánto cuestan.

Precios en dólares por millón de tokens, consultados en diciembre de 2026. Si un proveedor
los cambia, se actualizan aquí. La descripción de cada modelo resume la de su fabricante:
no es una medición propia.
"""

MODELS = {
    "claude-haiku-5-5": {
        "provider": "claude", "name": "Claude Haiku 5.5", "in": 0.10, "out": 0.50, "cache": 0.01,
        "for": "preguntas cortas, traducciones, clasificar, extraer datos, charla rápida"},
    "claude-sonnet-5-5": {
        "provider": "claude", "name": "Claude Sonnet 5.5", "in": 2.00, "out": 10.00, "cache": 0.10,
        "for": "trabajo diario: programar, analizar documentos, redactar textos largos"},
    "claude-opus-5-5": {
        "provider": "claude", "name": "Claude Opus 5.5", "in": 4.00, "out": 20.00, "cache": 0.20,
        "for": "problemas difíciles: razonamiento largo, código complejo, decisiones con muchos matices"},
    "gpt-6-luna": {
        "provider": "gpt", "name": "GPT-6 Luna", "in": 0.10, "out": 0.50,
        "for": "tareas sencillas y concretas, respuestas rápidas"},
    "gpt-6.1-terra": {
        "provider": "gpt", "name": "GPT-6.1 Terra", "in": 1.00, "out": 5.00,
        "for": "entender imágenes y escribir con un estilo claro y natural"},
    "gpt-6.2-sol": {
        "provider": "gpt", "name": "GPT-6.2 Sol", "in": 2.00, "out": 10.00,
        "for": "trabajo diario: programar, investigar, tareas de varios pasos"},
    "gpt-6.3-astra": {
        "provider": "gpt", "name": "GPT-6.3 Astra", "in": 8.00, "out": 40.00,
        "for": "los proyectos más difíciles de razonamiento y programación; es el más caro"},
}
# Modelos a los que puede llevar un rechazo de seguridad de Claude (solo para calcular el coste).
FALLBACK_PRICE = {"in": 5.00, "out": 25.00, "cache": 0.50}

# Parejas del chat doble: modelos de precio parecido en los dos proveedores.
PAIRS = {
    "economico": {"name": "Económico", "claude": "claude-haiku-5-5", "gpt": "gpt-6-luna"},
    "equilibrado": {"name": "Equilibrado", "claude": "claude-sonnet-5-5", "gpt": "gpt-6.2-sol"},
    "maximo": {"name": "Máxima calidad", "claude": "claude-opus-5-5", "gpt": "gpt-6.3-astra"},
}
HELPERS = {"claude": "claude-haiku-5-5", "gpt": "gpt-6-luna"}      # tareas internas, muy baratas
DEFAULTS = {"claude": "claude-sonnet-5-5", "gpt": "gpt-6.2-sol"}   # si falla el selector
SEARCH_COST = 0.01       # 10 $ por cada 1.000 búsquedas, en los dos proveedores
CONTAINER_COST = 0.03    # sesión de código de OpenAI para crear archivos
HAIKU_LONG = 100_000     # por encima, Haiku 5.5 cuesta 5 veces más


def provider(model: str) -> str:
    return MODELS[model]["provider"]


def price(model: str, prompt_tokens: int = 0) -> dict:
    p = MODELS.get(model) or FALLBACK_PRICE
    k = 5 if model == "claude-haiku-5-5" and prompt_tokens > HAIKU_LONG else 1
    return {"in": p["in"] * k, "out": p["out"] * k, "cache": p.get("cache", p["in"]) * k}


def cost(model: str, fresh: int, output: int, cached: int = 0, written: int = 0) -> float:
    """fresh: entrada nueva; cached: leída de la caché; written: guardada en la caché (+25 %)."""
    p = price(model, fresh + cached + written)
    return (fresh * p["in"] + written * p["in"] * 1.25 + cached * p["cache"] + output * p["out"]) / 1e6
