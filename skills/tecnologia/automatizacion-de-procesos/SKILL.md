---
name: "automatizacion-de-procesos"
description: "Úsala para encontrar qué tareas automatizar (con herramientas de automatización, scripts, RPA o IA), calcular su retorno y diseñar la automatización: 'qué podemos automatizar', 'perdemos horas en tareas repetitivas', 'automatiza este proceso', 'dónde aplicar IA en la empresa'. Entrega inventario priorizado, retorno y diseño paso a paso. Para rediseñar el proceso antes de automatizarlo, usa mejora-de-procesos."
metadata:
  author: "NEOWORLD-maker"
---

# Automatización de procesos

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: liberar horas de trabajo repetitivo con automatizaciones fiables y mantenibles. Automatizar un proceso malo solo produce errores más rápido: primero simplificar, luego automatizar.

## Modos
- **Inventario** (por defecto): detectar y priorizar oportunidades en un área o en toda la empresa.
- **Diseño**: una automatización concreta, paso a paso.
- **Aplicar IA**: dónde un modelo de lenguaje aporta (clasificar, extraer, redactar, resumir) y dónde no.

## 1. Detectar candidatos
Pide o deduce tareas con estas señales: repetitivas, con reglas claras, datos digitales, mucho volumen, copiar y pegar entre sistemas, errores humanos frecuentes. Por tarea: frecuencia, minutos por vez, personas, tasa de error, sistemas implicados.

## 2. Priorizar
- **Horas ahorradas al año** = veces al año × minutos ÷ 60.
- **Valor** = horas × coste por hora + coste de errores evitados.
- **Esfuerzo**: bajo (herramienta sin código, conectores estándar), medio (varias integraciones o API), alto (sistemas antiguos, mucha excepción, IA con validación).
- **Retorno** = valor anual ÷ (coste de construir + mantenimiento anual). Empieza por las de alto valor y bajo esfuerzo.

## 3. Diseño
- Disparador (qué lo pone en marcha), pasos, datos de entrada y salida, reglas de decisión.
- **Excepciones**: qué casos no automatizar y cómo pasan a una persona.
- Si usa IA: qué decide la IA, umbral de confianza, revisión humana en lo sensible (dinero, clientes, datos personales) y muestra periódica para controlar la calidad.
- Registro de ejecuciones, alertas de fallo y dueño de negocio y técnico.
- Seguridad: cuentas de servicio con mínimos permisos, nada de contraseñas en texto, datos personales tratados conforme a la normativa.

## 4. Medir
Horas ahorradas reales, errores, % de casos que pasan a persona y fallos. Revisión a los 30 días.

## Formato de respuesta
1. **Top oportunidades** (tabla: tarea, horas/año, valor, esfuerzo, retorno, tipo de solución).
2. **Diseño** de la elegida: diagrama en texto, pasos, excepciones, controles.
3. **Plan de implantación** con piloto.
4. **Riesgos** y cómo mitigarlos.

## Antes de entregar
- ¿Se ha preguntado si el paso se puede eliminar en vez de automatizar?
- ¿Cada automatización tiene dueño, alertas y vía manual de respaldo?

## Reglas
- Si falta información, pregunta solo lo que cambie el resultado (máximo 3 preguntas a la vez); para lo demás, avanza con supuestos marcados.
- No inventes capacidades de herramientas concretas: indica que se confirmen.
- No automatices decisiones con impacto en personas (contratación, crédito, despidos) sin revisión humana.
