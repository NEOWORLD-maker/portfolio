# Resultados medidos · primera ronda

**En corto:** 5 skills, 3 repeticiones con skill y 3 sin ella (30 respuestas). Con skill se cumple el criterio en 15 de 15 respuestas; sin skill, en 12 de 15. Toda la diferencia viene de un solo caso, `analista-viabilidad-comercializacion`. En los otros cuatro el modelo ya cumple sin ayuda, y con skill tarda más. **No hay ahorro de tiempo demostrado.**

**🇬🇧 In short:** 5 skills, 3 runs with and 3 without each (30 answers). The minimum criterion was met in 15/15 answers with the skill and 12/15 without it; the whole gap comes from one skill. The other four cases are too easy to show a difference, and answers with a skill took longer. No time saving is claimed.

## Resultados

Cumplimiento del «resultado mínimo» de [evaluacion.md](evaluacion.md) y mediana de segundos hasta la respuesta completa. Entre paréntesis, los tres tiempos.

| Skill | Nota editorial | Cumple sin skill | Cumple con skill | Segundos sin skill | Segundos con skill |
|---|:-:|:-:|:-:|---|---|
| [prevision-de-tesoreria](finanzas/prevision-de-tesoreria/SKILL.md) | 9 | 3/3 | 3/3 | **6,0** (6,0 · 6,1 · 5,8) | **13,2** (12,8 · 13,2 · 14,9) |
| [precios-y-margenes](finanzas/precios-y-margenes/SKILL.md) | 9 | 3/3 | 3/3 | **4,5** (4,5 · 5,1 · 4,4) | **13,1** (13,1 · 13,4 · 12,7) |
| [analista-viabilidad-comercializacion](direccion/analista-viabilidad-comercializacion/SKILL.md) | 9 | **0/3** | **3/3** | no llega a cumplir (9,3 · 9,6 · 10,0) | **24,6** (23,4 · 24,6 · 26,5) |
| [gestion-de-cobros](finanzas/gestion-de-cobros/SKILL.md) | 8 | 3/3 | 3/3 | **11,7** (9,8 · 11,7 · 12,4) | **16,0** (15,2 · 16,0 · 17,2) |
| [memo-de-decision](direccion/memo-de-decision/SKILL.md) | 8 | 3/3 (una, dudosa) | 3/3 | **7,7** (7,9 · 7,5 · 7,7) | **24,0** (24,0 · 27,2 · 23,7) |

Ninguna respuesta se rechazó por datos inventados: las cifras que no venían en la entrada estaban marcadas como supuesto, ejemplo o hueco por rellenar.

## Qué se vio en cada caso

- **prevision-de-tesoreria.** Las seis respuestas dan saldo −20 y dicen que faltan 20. Todas avisan además de un hueco de hasta 40 si los pagos vencen antes que los cobros. Con skill se añaden escenarios y se dejan las semanas 2 a 13 «sin datos» en lugar de inventarlas.
- **precios-y-margenes.** Las seis dan 80 sin IVA y advierten del error de sumar el 25 % al coste. Con skill se añaden descuentos, suelo, mercado, valor y sensibilidad.
- **analista-viabilidad-comercializacion.** Las seis proponen una oferta con precio y botón de pago. Sin skill, ninguna separa lo que se sabe de lo que se supone. Con skill, las tres etiquetan los supuestos, exigen pagos reales como prueba de demanda (una lo resume así: «los "me gusta" y las encuestas no cuentan, los pagos sí») y ponen fecha, presupuesto y número de pagos para seguir o parar. El veredicto no es estable: dos veces «GO CON CONDICIONES» y una «PIVOTAR».
- **gestion-de-cobros.** Las seis resuelven la disputa antes de escalar y separan el importe no discutido. Con skill se añaden responsables, plazos y guion de llamada.
- **memo-de-decision.** Las seis calculan cuándo el coste de un fallo hace ganar a uno u otro. Una respuesta sin skill habla de «fallo del proveedor» y no llama retraso a ese coste; con una lectura literal del criterio, sin skill serían 2/3. Con skill sale un memo completo, pero la recomendación cambia: dos veces fiable más piloto con el barato, y una vez una prueba 20/80 con el barato.

## Cómo se midió

- **Fecha:** 23 de diciembre de 2026.
- **Modelo:** Claude Opus 5.6 (`claude-opus-5-6`), el mismo en ambas condiciones, ejecutado con agentes de Claude Code. Es el modelo configurado; no se pudo comprobar en un registro por respuesta.
- **Versión de las skills:** la del commit `85ed054`.
- **Elección:** tres skills tienen un 9. Para las otras dos hay un empate de muchas con un 8; se tomaron las dos primeras según el orden de [README.md](README.md).
- **Entrada:** el texto literal de la tabla de casos, una sola petición por contexto nuevo, sin conversación previa. Con skill, el agente leía antes el `SKILL.md`; sin skill, no usaba ninguna herramienta.
- **Criterios:** su interpretación se escribió antes de ejecutar los casos.
- **Tiempo:** duración total de cada ejecución. Con skill incluye leer el archivo.

## Limitaciones

1. **Los contextos eran nuevos, pero no chats vacíos.** Los agentes cargan instrucciones propias de Claude Code y pueden ver las reglas de este repositorio y una lista de otras skills. Afecta a las dos condiciones, pero no equivale a un chat limpio de Claude.ai.
2. **La evaluación no es ciega.** Puntuó otra instancia de Claude que sabía qué respuestas llevaban skill. Falta una revisión humana.
3. **Un caso y tres repeticiones por skill son muy pocos** para generalizar o hablar de significación estadística.
4. **Los casos son fáciles para este modelo.** Cuatro de cinco no distinguen entre usar la skill o no. Que haya empate en el mínimo no demuestra que la skill no aporte, ni que aporte: no se puntuó la calidad del contenido extra.
5. **El tiempo no mide trabajo ahorrado.** Solo cuenta lo que tarda el modelo, no lo que tarda una persona en leer, corregir o completar. Las ejecuciones se lanzaron en tandas simultáneas de distinto tamaño, lo que puede alterar los segundos.
6. **La entrada de viabilidad es ambigua.** La mayoría de las respuestas entendió «sin ventas» como «sin vender en persona», no como «sin haber vendido todavía». Eso puede perjudicar a la condición sin skill.
7. **Sin búsqueda web.** `analista-viabilidad-comercializacion` pide consultar datos actuales; aquí no podía, así que no se midió esa parte.
8. No se midieron coste, correcciones posteriores ni la ponderación de 0 a 10 de [comprobaciones.md](../docs/comprobaciones.md). Las respuestas completas no se publican.

## Qué haría falta después

Casos más difíciles, con datos incompletos o contradictorios, y una revisión ciega por una persona. Hasta entonces, las notas del catálogo siguen siendo editoriales.
