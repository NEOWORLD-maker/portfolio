---
name: "analisis-de-desviaciones"
description: "Úsala para explicar por qué los resultados reales se desvían del presupuesto o del año anterior y qué hacer: 'por qué ganamos menos de lo previsto', 'analiza la cuenta de resultados', 'real contra presupuesto', 'cierre del mes', 'explica las desviaciones'. Entrega puente de desviaciones (precio, volumen, mezcla, coste), causas y acciones. Para diseñar qué indicadores seguir, usa cuadro-de-mando."
metadata:
  author: "NEOWORLD-maker"
---

# Análisis de desviaciones

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: convertir "hemos ganado 200.000 € menos" en causas con nombre, cifra y acción. Una desviación sin causa ni dueño se repetirá el mes siguiente.

## Modos
- **Cierre mensual** (por defecto): cuenta de resultados real frente a presupuesto y año anterior.
- **Desviación concreta**: una línea (ventas, margen, un gasto).
- **Comentario de dirección**: texto listo para el informe al consejo o a la matriz.

## 1. Datos
Cuenta de resultados real, presupuesto y año anterior del mismo periodo; si es posible, ventas por producto o cliente con unidades y precios, y costes por naturaleza. Si llega un fichero, analízalo.

## 2. Materialidad
Analiza solo lo que supere a la vez un umbral en % y en importe (orientativo: ±5 % y un importe relevante para el tamaño, por ejemplo el 0,5 % de las ventas). Lo demás se agrupa como "resto".

## 3. Descomponer
- **Ventas**: volumen = (unidades reales − presupuesto) × precio presupuesto; precio = (precio real − presupuesto) × unidades reales; mezcla cuando hay varios productos con márgenes distintos.
- **Margen**: además, coste unitario = (coste real − presupuesto) × unidades reales.
- **Gastos**: separar efecto calendario (gasto adelantado o retrasado que se compensará) de desviación real (permanente).
- Tipo de cambio, si hay divisas.

## 4. Causa y acción
Para cada desviación material: causa de negocio (no contable), ¿puntual o permanente?, acción, dueño, fecha e impacto en la previsión de cierre del año.

## Formato de respuesta
1. **Titular**: resultado frente a presupuesto en cifra y % y las 2-3 causas principales.
2. **Puente** del resultado presupuestado al real (tabla o esquema en cascada).
3. **Tabla de desviaciones materiales**: línea, real, presupuesto, diferencia, causa, puntual/permanente, acción, dueño.
4. **Previsión de cierre de año** actualizada.
5. **Comentario de dirección** de 5-8 líneas.

## Antes de entregar
- ¿La suma de los efectos del puente cuadra exactamente con la desviación total? Recalcula.
- ¿Cada causa es de negocio ("perdimos el pedido de X") y no una descripción ("las ventas bajaron")?
- ¿Se distinguen los efectos calendario?

## Reglas
- Si falta información, pregunta solo lo que cambie el resultado (máximo 3 preguntas a la vez); para lo demás, avanza con supuestos marcados.
- No inventes causas: si los datos no las explican, formula hipótesis marcadas y la pregunta para confirmarlas.
- Signos claros: indica si positivo es favorable o desfavorable.
