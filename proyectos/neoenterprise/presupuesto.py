"""Estimación local de gasto GPT a precios de lista, en dólares."""
import math
from dataclasses import dataclass

# Precio en dólares por millón de tokens (entrada, salida), para el tope de gasto.
# Si usas otro modelo, añade sus precios aquí antes de activar el límite.
PRICES = {
    "gpt-6.3-astra": (8.00, 40.00),
    "gpt-6.2-sol":   (2.00, 10.00),
    "gpt-6.1-terra": (1.00, 5.00),
    "gpt-6-luna":    (0.10, 0.50),
}
WEB_SEARCH_COST = 0.01       # 10 $ por 1.000 búsquedas
CONTAINER_COST = 0.03        # contenedor de 1 GB por sesión de 20 minutos
MAX_OUTPUT_TOKENS = 32000
MAX_TOOL_CALLS = 20


@dataclass(frozen=True)
class Plan:
    tokens: int
    calls: int
    estimated_input: int


def budget_setting(raw):
    try:
        value = float(raw.replace(",", "."))
    except ValueError:
        return 3.0
    return value if math.isfinite(value) and value >= 0 else 3.0


def plan(state, budget, system, message, files, new_container):
    # La API no da el consumo final de archivos y búsquedas por anticipado.
    prior = state.get("context_tokens", 0)
    fresh = math.ceil((len(system) + len(message)) / 3) + 256 + 4096 * len(files)
    size = prior + fresh
    if budget == 0:
        return Plan(MAX_OUTPUT_TOKENS, MAX_TOOL_CALLS, size)
    if state["model"] not in PRICES:
        raise ValueError("Configura el precio del modelo en presupuesto.py antes de continuar.")
    price_in, price_out = PRICES[state["model"]]
    room = budget - state["spent"] - (CONTAINER_COST if new_container else 0)
    # El contexto previo procede del uso del último turno. El margen solo
    # cubre las entradas nuevas estimadas. No se presupone un acierto de caché.
    room -= (prior + fresh * 1.25) * price_in / 1_000_000
    # Reserva al menos una herramienta y 512 tokens antes de crear el contenedor.
    calls = min(MAX_TOOL_CALLS, math.floor((room - 512 * price_out / 1_000_000) / WEB_SEARCH_COST))
    if calls < 1:
        raise ValueError("Saldo insuficiente para otra respuesta. Revisa NEOENTERPRISE_BUDGET_USD.")
    tokens = math.floor((room - calls * WEB_SEARCH_COST) * 1_000_000 / price_out)
    return Plan(min(MAX_OUTPUT_TOKENS, tokens), calls, size)
