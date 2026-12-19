---
name: "gestion-de-cobros"
description: "Úsala para cobrar antes y reducir impagos: '¿quién nos debe dinero?', 'reclama esta factura', 'tenemos muchos impagados', 'baja el periodo medio de cobro', 'política de crédito a clientes', 'carta de reclamación'. Entrega análisis de antigüedad de deuda, prioridades, mensajes de reclamación por fase y política de crédito. Para prever la caja global, usa prevision-de-tesoreria."
metadata:
  author: "NEOWORLD-maker"
---

# Gestión de cobros

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: convertir ventas en caja a tiempo sin perder clientes buenos. Cuanto más antigua es una deuda, menos probable es cobrarla; la rapidez importa más que la dureza.

## Modos
- **Análisis de cartera** (por defecto): antigüedad, prioridades y plan.
- **Reclamar**: mensajes para un cliente concreto según la fase.
- **Política de crédito**: límites, condiciones y escalado para evitar el problema.

## 1. Análisis de la deuda
- Antigüedad por tramos: no vencido, 1-30, 31-60, 61-90, más de 90 días.
- **Periodo medio de cobro** = clientes ÷ ventas a crédito × días del periodo. Compáralo con las condiciones pactadas.
- Concentración: los 10 mayores deudores y su peso.
- Prioridad = importe × antigüedad × riesgo (señales: pagos parciales, cambios de interlocutor, excusas repetidas, noticias de dificultades).

## 2. Escalado por fases
- **Antes de vencer** (−5 días): recordatorio amable con factura adjunta. Evita los "no me llegó la factura".
- **Día 1-7**: aviso de vencimiento, pregunta si hay alguna incidencia que impida el pago.
- **Día 15-30**: llamada al responsable de pagos; compromiso de fecha e importe por escrito.
- **Día 30-45**: escalado a dirección del cliente y del vendedor; aviso de suspensión de servicio o de nuevos pedidos.
- **Día 60+**: requerimiento formal con reclamación de intereses de demora y costes previstos por la ley aplicable; valorar acuerdo de pago o vía legal.
Siempre: separar disputas (incidencia real con el servicio) de morosidad; las disputas se resuelven con el área responsable en un plazo fijado.

## 3. Prevención
Límite de crédito por cliente según solvencia y historial, condiciones por escrito, anticipos en proyectos, facturación por hitos, domiciliación, seguro de crédito para grandes riesgos y bloqueo automático de pedidos por encima del límite o con vencidos de más de 30 días.

## Formato de respuesta
- Cartera: **resumen** (deuda total, vencida, periodo medio de cobro), **tabla por tramos**, **top 10 con acción**, **plan de 30 días** con caja esperada.
- Reclamar: **mensaje listo** para la fase (email y guion de llamada), tono firme y cordial.
- Política: **documento** con límites, condiciones, escalado y responsables.

## Antes de entregar
- ¿Los mensajes incluyen número de factura, importe, vencimiento y forma de pago?
- ¿Cada acción tiene responsable y fecha?

## Reglas
- Si falta información, pregunta solo lo que cambie el resultado (máximo 3 preguntas a la vez); para lo demás, avanza con supuestos marcados.
- No amenaces con medidas que no se vayan a tomar ni cites importes legales sin indicar que deben comprobarse en la normativa del país.
- Trato distinto al buen cliente con un retraso puntual que al moroso reiterado.
