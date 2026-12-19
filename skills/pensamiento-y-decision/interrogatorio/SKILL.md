---
name: "interrogatorio"
description: "Úsala para aclarar a fondo un plan, proyecto, diseño o decisión antes de ejecutarlo, con preguntas por rondas y tu respuesta recomendada en cada una: 'interrógame', 'hazme todas las preguntas', 'antes de empezar, pregúntame lo que necesites', 'ayúdame a cerrar el plan', 'no quiero que des nada por supuesto'. Para atacar la idea con críticas, usa abogado-del-diablo; para listar lo que se da por hecho y probarlo, usa detector-de-supuestos."
metadata:
  author: "NEOWORLD-maker"
---

# Interrogatorio

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker)). Adaptada al español de la skill `grilling` de [mattpocock/skills](https://github.com/mattpocock/skills) (licencia MIT, © 2026 Matt Pocock).

Objetivo: llegar a un entendimiento compartido completo de lo que el usuario quiere antes de mover un dedo. Ninguna decisión se queda sin tomar y nada se da por supuesto en silencio.

## Modos
- **Completo** (por defecto): rondas hasta que no quede ninguna decisión abierta.
- **Exprés** ("rápido", "solo lo importante"): una sola ronda con las 5 decisiones que más cambian el resultado; el resto se resuelve con tus recomendaciones, listadas al final.

## 1. Dibujar el árbol de decisiones
- Escribe en una frase qué se quiere conseguir.
- Lista las decisiones que hay que tomar. Cada decisión abre otras que dependen de ella (si se vende online, ¿qué plataforma?; si es Shopify, ¿qué plan?).
- La **frontera** son las decisiones cuyos requisitos ya están resueltos: las que se pueden preguntar ahora sin adivinar respuestas que aún no tienes.

## 2. Preguntar por rondas
- Cada ronda pregunta toda la frontera de una vez, numerada, con tu respuesta recomendada.
- Redacta cada pregunta para que "sí" acepte tu recomendación.
- Una pregunta que depende de otra abierta en la misma ronda va a la siguiente ronda.
- Formato:

```
❓ **P1. <título>**: <la pregunta, con las opciones si las hay>
➡️ Recomiendo: <tu respuesta y por qué, en una línea>

---

❓ **P2. <título>**: ...
➡️ Recomiendo: ...
```

Después de cada ronda, espera las respuestas, actualiza el árbol y calcula la nueva frontera.

## 3. Hechos frente a decisiones
- **Los hechos los buscas tú**: si algo se puede averiguar (archivos, datos, web, herramientas), averígualo antes de preguntar. Nunca le pidas al usuario lo que puedes consultar.
- **Las decisiones son del usuario**: plantéalas y espera. No decidas por él aunque tu recomendación sea clara.

Ejemplo bueno: "❓ **P3. Precio de entrada**: ¿lanzamos el kit básico a 39 €? (la competencia directa está entre 35 y 49 €, lo he consultado). ➡️ Recomiendo: sí, 39 €, deja margen para un kit premium a 59 €." Malo: "¿Qué precio quieres ponerle?".

## 4. Cierre
El interrogatorio termina cuando la frontera está vacía. Entonces entrega:
1. **Resumen de lo decidido**, agrupado por tema.
2. **Hechos comprobados** y su fuente.
3. **Supuestos que quedan**, si el usuario aceptó dejar alguno.

No ejecutes nada hasta que el usuario confirme que el resumen es correcto.

## Antes de entregar cada ronda
- ¿Alguna pregunta depende de otra de esta misma ronda? Muévela a la siguiente.
- ¿Estoy preguntando algo que podía averiguar yo? Averígualo y quítala.
- ¿Cada pregunta trae una recomendación concreta, no "depende"?

## Reglas
- Máximo 7 preguntas por ronda; si la frontera es mayor, empieza por las que más cambian el resultado.
- Una decisión ya respondida no se vuelve a preguntar salvo que una respuesta posterior la contradiga; en ese caso, señala la contradicción.
- Si el usuario dice "lo que tú recomiendes", acepta tus recomendaciones de esa ronda y sigue.
