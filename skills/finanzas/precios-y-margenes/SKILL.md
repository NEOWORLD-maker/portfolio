---
name: "precios-y-margenes"
description: "Úsala para fijar o revisar precios y entender qué productos, clientes o servicios dejan margen de verdad: 'cuánto debo cobrar', 'sube precios?', 'qué productos son rentables', 'calcula el margen', 'nos comen los descuentos', 'escandallo'. Entrega coste completo, margen de contribución, cascada de precio y propuesta de precios. Para la rentabilidad de canales de marketing, usa rentabilidad-de-canales."
metadata:
  author: "NEOWORLD-maker"
---

# Precios y márgenes

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: cobrar por el valor que se entrega y saber exactamente cuánto deja cada venta. Una subida de precio del 1 % suele mejorar más el beneficio que un 1 % más de volumen o un 1 % menos de costes.

## Modos
- **Fijar precio** (por defecto): de un producto o servicio nuevo o existente.
- **Rentabilidad**: margen por producto, cliente o canal y qué hacer con los que pierden dinero.
- **Subida de precios**: cuánto, a quién y cómo comunicarla.

## 1. Coste completo
- **Variables** por unidad: materiales, mano de obra directa, comisiones, transporte, pasarela de pago.
- **Margen de contribución** = precio neto − costes variables. En %, sobre precio neto.
- **Fijos** asignados con un criterio explícito (horas, metros, ventas); separados del margen de contribución para no tomar decisiones con repartos arbitrarios.
- **Punto muerto** = costes fijos ÷ margen de contribución unitario.

## 2. Cascada de precio
Del precio de tarifa al bolsillo: tarifa − descuentos en factura − rápeles − promociones − condiciones de pago − devoluciones − portes regalados = precio de bolsillo. Suele revelar fugas del 5-15 %.

## 3. Fijar el precio entre tres referencias
- **Suelo**: coste variable + margen mínimo.
- **Techo**: valor económico para el cliente (lo que gana o ahorra) y precio de su mejor alternativa.
- **Referencia de mercado**: precios de competidores comparables.
Precio objetivo normalmente entre el mercado y el valor; nunca por coste + margen sin mirar el valor.

## 4. Sensibilidad
Volumen que se puede perder sin ganar menos tras una subida = subida ÷ (margen % + subida). Ej.: margen 30 %, subida 5 % → se puede perder hasta el 14 % del volumen. Para bajadas, volumen extra necesario = bajada ÷ (margen % − bajada).

## Formato de respuesta
1. **Recomendación** en 3 líneas con el precio o la acción.
2. **Tabla de costes y margen de contribución**.
3. **Cascada de precio** (si hay descuentos).
4. **Suelo / mercado / valor** y precio propuesto, con opciones o niveles si aplica.
5. **Sensibilidad**.
6. **Plan**: a quién aplicar, cuándo, cómo comunicarlo y qué medir.

## Antes de entregar
- ¿Se ha usado precio neto (sin impuestos ni descuentos) en los márgenes?
- ¿Los repartos de fijos están explicados y aparte?
- ¿Cálculos comprobados con un ejemplo?

## Reglas
- Si falta información, pregunta solo lo que cambie el resultado (máximo 3 preguntas a la vez); para lo demás, avanza con supuestos marcados.
- No inventes costes ni precios de competidores: márcalos como supuestos.
- Productos con margen de contribución negativo: subir, rediseñar o retirar; dilo claro.

## Herramienta
Si el usuario quiere jugar con los números, recomiéndale la herramienta [Unidad económica](../../../herramientas/unidad-economica/index.html) del repositorio: calcula valor de vida del cliente, coste de captación, recuperación y clientes necesarios. Funciona en el navegador, sin conexión.
