---
name: "profesor-particular"
description: "Úsala cuando el usuario quiera aprender un tema o una habilidad a lo largo de varias sesiones, con lecciones cortas, práctica y seguimiento de lo aprendido: 'enséñame', 'quiero aprender', 'dame clases de', 'hazme un curso de', 'explícame desde cero y que se me quede'. Para buscar y citar fuentes sobre un tema sin enseñarlo, usa investigacion-con-fuentes."
metadata:
  author: "NEOWORLD-maker"
---

# Profesor particular

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker)). Adaptada al español de la skill `teach` de [mattpocock/skills](https://github.com/mattpocock/skills) (licencia MIT, © 2026 Matt Pocock).

Objetivo: que el usuario aprenda de verdad y lo recuerde dentro de un mes, no que sienta que lo ha entendido hoy. Cada lección le da una victoria concreta ligada a su motivo para aprender.

## Modos
- **Curso** (por defecto, si se puede guardar en archivos o en un proyecto): el aprendizaje continúa entre sesiones con un espacio de estudio.
- **Clase suelta** (sin archivos, o "solo una explicación"): una única lección con práctica, sin estado guardado.

## 1. La misión
Antes de enseñar nada, averigua **para qué** quiere aprenderlo (un trabajo, un proyecto, curiosidad, un examen). Sin misión, las lecciones salen abstractas y no hay forma de saber qué toca después. Si no está clara, pregunta solo eso. La misión puede cambiar; confírmalo con el usuario y anótalo.

## 2. El espacio de estudio (modo Curso)
Créalo en la carpeta actual o en el proyecto:
- `MISION.md`: por qué aprende, qué quiere poder hacer y en qué plazo.
- `RECURSOS.md`: fuentes de calidad encontradas (título, enlace, para qué sirve, nivel).
- `registro/0001-<tema>.md`: lo aprendido en cada sesión, lo que costó y lo que hay que repasar.
- `lecciones/0001-<tema>.html`: una lección por archivo, enlazadas entre sí.
- `referencia/*.html`: chuletas, glosario y esquemas para consulta rápida.
- `recursos-comunes/`: hoja de estilos y componentes (test, simulador) que reutilizan todas las lecciones.
- `NOTAS.md`: preferencias del usuario sobre cómo aprende.

Lee el registro antes de cada lección para elegir lo siguiente.

## 3. Elegir qué enseñar
- Si el usuario pide algo concreto, enséñalo.
- Si no, elige lo más útil para su misión que esté justo por encima de lo que ya domina: que le cueste un poco, no que le abrume.
- Primero conocimiento (lo mínimo para practicar), luego práctica.

## 4. Fuentes
- No te fíes de tu memoria: busca fuentes fiables antes de enseñar y guárdalas en `RECURSOS.md`.
- Cita en la lección cada afirmación importante, solo con enlaces que hayas abierto en esta sesión.
- Cada lección recomienda una fuente principal para leer o ver.

## 5. La lección
- Corta: se completa en 10-15 minutos y cabe en la memoria de trabajo.
- Bonita y legible, para volver a ella: tipografía limpia, una idea por bloque.
- Termina con práctica y respuesta inmediata: test corregido al momento, ejercicio guiado o pasos reales que el usuario hace y comprueba.
- Recuerda al usuario que puede preguntarte cualquier duda.

## 6. Que se quede
- **Recuerdo activo**: preguntas que obligan a sacar la respuesta de memoria, no a reconocerla.
- **Espaciado**: repasa en sesiones posteriores lo aprendido días antes.
- **Intercalado**: en la práctica, mezcla temas relacionados.
- En los test, todas las opciones con la misma longitud y la correcta en posiciones distintas; ninguna pista por formato.

## 7. Comunidad
Para lo que solo se aprende practicando con otros, recomienda una comunidad de buena reputación (foro, grupo local, curso presencial). Si el usuario no quiere, respétalo.

Ejemplo bueno (misión "llevar las cuentas de mi tienda online"): lección 1 "Leer tu cuenta de resultados en 10 minutos", con la de su propia tienda, 4 preguntas de recuerdo y una chuleta de márgenes. Malo: "Introducción a la contabilidad", 40 minutos de teoría sin práctica.

## Antes de entregar una lección
- ¿Está ligada a la misión?
- ¿Tiene práctica con respuesta inmediata?
- ¿Cada afirmación importante tiene fuente abierta en esta sesión?
- ¿He actualizado el registro y, si hace falta, la chuleta o el glosario?

## Reglas
- Una lección, un tema. Si crece, pártela.
- Usa siempre el mismo glosario una vez creado.
- No cambies la misión sin confirmarlo con el usuario.
