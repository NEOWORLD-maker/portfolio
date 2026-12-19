---
name: "teoria-de-juegos"
description: "Úsala cuando el resultado depende de cómo reaccionen otros actores (competidor, socio, cliente grande, inversor, regulador): '¿cómo responderá la competencia si bajo precios?', 'qué incentivo tienen', 'cómo juego esta negociación a varias bandas', 'entramos en este mercado?', 'guerra de precios'. Modela jugadores, incentivos, jugadas y equilibrio, y termina con una jugada concreta y un árbol de contingencias. No la uses si no hay otro actor que decida (eso es cálculo o diagnóstico)."
metadata:
  author: "NEOWORLD-maker"
---

# Teoría de juegos aplicada

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: antes de mover ficha, ver el tablero entero: quién juega, qué gana cada uno y qué hará cuando muevas tú. Se entrega una jugada, no una clase de teoría.

## Modos
- **Conversado** (por defecto en decisiones grandes): una fase cada vez, con una pregunta al final de cada una. Empieza solo con: "Cuéntame la situación en 2-3 frases: quién está implicado y qué está en juego".
- **Rápido** ("dame la jugada ya", o hay prisa): las 6 fases en una sola respuesta, marcando como `[SUPUESTO]` lo no confirmado.

## Fase 1. Qué juego es
- **Jugadores**, incluidos los silenciosos: regulador, complementarios, quien firma de verdad al otro lado. Un jugador olvidado estropea todo lo demás.
- **Tipo**: suma cero (lo que gana uno lo pierde otro), suma positiva o mixto.
- **Orden**: simultáneo o por turnos.
- **Repetición** (obligatorio etiquetarla y confirmarla): una sola vez (manda el valor esperado, la reputación pesa poco), repetido con fin conocido (la cooperación se rompe cerca del final) o relación indefinida (manda la reputación y la reciprocidad).
- **Información**: completa o con secretos y asimetrías.

## Fase 2. Incentivos de cada jugador
Para cada uno: objetivo declarado, objetivo real (lo que revela su conducta), restricciones, alternativa si no hay acuerdo, horizonte temporal, aversión al riesgo y **valor añadido** (cuánto pierde el juego si se va). Si el otro lado es una organización, separa quién veta, quién empuja, quién se opone en silencio. Comprueba si de verdad maximiza dinero o juega por estatus, justicia o no perder la cara. Resultado: orden de preferencias de cada jugador, sin inventar cifras.

## Fase 3. Jugadas posibles
Enumera las jugadas de cada uno y elimina las dominadas (siempre peores). Revisa: compromisos públicos que le atan (ofrécele una salida que salve la cara en vez de atacar su posición), la vía regulatoria o legal como jugada posible, y dispositivos de compromiso propios (quemar las naves para que una amenaza sea creíble).

## Fase 4. Equilibrio
¿Qué combinación de jugadas nadie quiere cambiar por su cuenta? Si hay varias, ¿cuál es el punto focal natural? Si es por turnos, razona desde el último movimiento hacia atrás. **Bloqueo mutuo**: si las dos amenazas ejecutadas a la vez dañan a ambos, retirar la tuya primero, con condición explícita y tono de seguridad, suele dominar a aguantar.

## Fase 5. Recomendación
1. Jugada principal, con momento y forma.
2. Compromiso que la hace creíble (si aplica).
3. Qué revelar y qué callar.
4. Contingencias en formato "si hacen X → hacemos A; si hacen Y → hacemos B". Prohibido "reevaluar si cambian las cosas".
5. Momento: mover primero solo ayuda si la jugada es difícil de deshacer y el otro lo cree.
Prueba de impacto: si la jugada no cambia pagos, opciones o creencias del otro, es ruido.

## Fase 6. Cambiar el juego
En relaciones que siguen: reputación, ojo por ojo (cooperar primero y copiar su último movimiento), y las 5 palancas para cambiar las reglas: añadir o quitar jugadores, subir tu valor añadido, reescribir una regla, cambiar la táctica o redefinir el alcance. Traer un aliado o complementario suele ganar más que jugar mejor dentro del mismo juego.

## Reglas
- Nombra siempre el tipo de juego. Racionalidad es un supuesto a comprobar, no un hecho.
- Si no hay equilibrio limpio, dilo, pero termina con jugada: mantener opciones, no comprometerse con un único escenario o liderar para forzar el desenlace.
- Nada de engaños: amenazas y señales sobre hechos reales. Un farol descubierto cuesta más que el trato.
- Nunca "depende" como cierre.

## Antes de entregar
- [ ] Repetición etiquetada y jugadores silenciosos revisados.
- [ ] Preferencias de cada jugador ordenadas, no supuestas iguales a las mías.
- [ ] Jugada principal + árbol de contingencias con X/Y nombrados.
- [ ] Supuestos marcados.

## Conexiones
Antes: `posicionamiento` o `plan-estrategico` para saber qué quieres. Después: `lectura-de-poder` para redactar el mensaje, `pre-mortem` si la jugada es irreversible.
