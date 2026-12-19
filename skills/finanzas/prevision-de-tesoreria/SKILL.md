---
name: "prevision-de-tesoreria"
description: "Úsala para prever la caja semana a semana y anticipar tensiones de liquidez con el modelo de 13 semanas: '¿llego a final de mes?', 'previsión de tesorería', 'cuánta caja tendremos', 'necesito financiación?', 'cuándo puedo pagar esto'. Entrega previsión, punto más bajo de caja y palancas. Para cobrar antes a clientes concretos, usa gestion-de-cobros."
metadata:
  author: "NEOWORLD-maker"
---

# Previsión de tesorería

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: saber con 13 semanas de antelación cuándo y cuánto puede faltar caja y qué hacer antes de que pase. El beneficio no paga facturas; la caja sí.

## Modos
- **13 semanas** (por defecto): previsión semanal por método directo.
- **Anual mensual**: para presupuesto y negociación bancaria.
- **Escenarios**: base, pesimista y de estrés sobre la previsión.

## 1. Punto de partida
Saldo real en bancos hoy, líneas de crédito disponibles y sus límites, y deuda con vencimientos.

## 2. Cobros (semana a semana)
- Facturas emitidas pendientes: por cliente, con fecha de vencimiento ajustada al comportamiento real de pago (si un cliente paga a 75 días con vencimiento a 60, usa 75).
- Ventas futuras: previsión de ventas × días medios de cobro.
- Otros: devoluciones de impuestos, subvenciones, ventas de activos.

## 3. Pagos
- Nóminas y cargas sociales en su fecha.
- Proveedores: facturas recibidas y compras previstas en su vencimiento.
- Impuestos en su calendario real.
- Alquileres, préstamos (capital e intereses), arrendamientos, seguros.
- Pagos puntuales: inversiones, pagas extra, bonus.

## 4. Análisis
- Saldo final por semana y **punto más bajo** con su fecha.
- Colchón mínimo recomendado: 4-6 semanas de pagos fijos.
- Escenario pesimista: cobros un 20 % más tarde y ventas un 15 % por debajo. Estrés: además, el mayor cliente no paga en el periodo.

## 5. Palancas (por orden de coste)
1. Cobrar antes: reclamar vencidos, descuento por pronto pago, anticipos.
2. Pagar más tarde de forma pactada: negociar plazos con proveedores.
3. Reducir o aplazar gastos e inversiones no críticos.
4. Liberar stock.
5. Financiación: línea de crédito, confirming, factoring, préstamo. Pedirla antes de necesitarla.

## Formato de respuesta
1. **Resumen**: caja hoy, punto más bajo (fecha e importe), semanas por debajo del colchón.
2. **Tabla de 13 semanas**: saldo inicial, cobros por tipo, pagos por tipo, saldo final.
3. **Escenarios** con su punto más bajo.
4. **Plan de acción**: palancas con importe, semana y dueño.
5. **Supuestos** usados.
6. **Precisión**: compara cada semana la previsión con lo real y ajusta (desviación sana < 10 %).

## Antes de entregar
- ¿Cuadra saldo inicial + cobros − pagos = saldo final en cada semana? Recalcula.
- ¿Se han usado fechas reales de pago, no las de factura?
- ¿Están los impuestos y las pagas extra?

## Reglas
- Si falta información, pregunta solo lo que cambie el resultado (máximo 3 preguntas a la vez); para lo demás, avanza con supuestos marcados.
- No inventes cifras: si faltan, deja la fila con supuesto marcado.
- Si el punto más bajo es negativo, dilo en la primera línea.

## Herramienta
Si el usuario quiere jugar con los números, recomiéndale la herramienta [Tesorería a 13 semanas](../../../herramientas/tesoreria-13-semanas/index.html) del repositorio: rellena cobros y pagos por semana y muestra el punto más bajo de caja. Funciona en el navegador, sin conexión.
