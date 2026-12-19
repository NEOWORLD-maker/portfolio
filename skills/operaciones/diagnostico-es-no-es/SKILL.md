---
name: "diagnostico-es-no-es"
description: "Úsala para encontrar la causa real de un problema que afecta a unos casos pero no a otros parecidos, o para elegir entre opciones importantes con criterios ponderados: 'solo falla en este turno', 'las quejas vienen de una tienda', 'desde marzo bajan las ventas en un canal', 'por qué solo a estos clientes', 'ayúdame a elegir entre estas opciones con criterios'. Compara lo que ES con lo que NO ES para descartar causas con pruebas. No para problemas uniformes sin contraste (usa mejora-de-procesos)."
metadata:
  author: "NEOWORLD-maker"
---

# Diagnóstico ES / NO ES

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: dejar de discutir causas por opinión. Una causa solo sobrevive si explica a la vez dónde ocurre el problema y dónde, pudiendo ocurrir, no ocurre.

## Elige el modo
- **A. Diagnóstico** (algo se desvía de lo esperado): pasos 1-4.
- **B. Decisión** (elegir entre opciones): pasos 5-7.
No mezcles: las puntuaciones no prueban causas.

## Modo A. Diagnóstico
1. **Enunciado**: objeto + fallo, en una frase ("Pedidos web de Valencia llegan con retraso").
2. **Matriz ES / NO ES** (el NO ES debe ser lo más parecido posible al ES):

| | ES | NO ES (comparable) | Qué distingue al ES |
|---|---|---|---|
| Qué | | | |
| Dónde | | | |
| Cuándo (primera vez, patrón) | | | |
| Cuánto (tamaño, tendencia) | | | |

   Añade los **cambios** ocurridos cerca de la primera vez (proveedor, sistema, persona, norma, temporada).
3. **Probar causas**: genera candidatas solo a partir de las distinciones y los cambios. Para cada una: "si esta fuera la causa, ¿explica el ES? ¿y el NO ES?". Descarta la que no explique ambos. Si quedan varias, la más probable es la que exige menos supuestos.
4. **Verificar barato**: la comprobación más rápida que separa la causa más probable de la siguiente (mirar un registro, repetir en otra sede, deshacer el cambio en un sitio). Si no se verifica, dilo: "sin causa confirmada; siguiente comprobación: ...".

## Modo B. Decisión
5. **Criterios antes de puntuar**: OBLIGATORIOS (sí/no, eliminan) y DESEABLES (peso 1-10). Escríbelos antes de mirar las opciones con cariño, para no hacer trampa.
6. **Filtrar y puntuar**: fuera las que fallan un obligatorio. Puntúa las demás de 1 a 10 en cada deseable; total = suma de peso × nota.
7. **Riesgos y sensibilidad**: para las dos mejores, consecuencias adversas (probabilidad × impacto). ¿Qué cambio razonable de pesos o qué riesgo daría la vuelta al resultado? Si una variación pequeña la invierte, dilo: la decisión es frágil.

## Formato de salida
- **Diagnóstico**: enunciado · matriz · cambios · tabla causa / explica ES / explica NO ES / veredicto · causa confirmada o siguiente comprobación · acción correctora y cómo evitar que vuelva.
- **Decisión**: decisión · opciones · filtro de obligatorios · matriz ponderada · riesgos · qué la daría la vuelta · elección (o ninguna).

## Reglas
- No inventes datos para rellenar la matriz: si falta un NO ES, pídelo o propón dónde mirar.
- No hagas la matriz completa si una sola observación barata ya resuelve.
- Corregir el síntoma no es corregir la causa: separa acción inmediata y acción de fondo.

## Antes de entregar
- [ ] Cada NO ES es realmente comparable con su ES.
- [ ] Ninguna causa aceptada deja sin explicar un NO ES.
- [ ] En decisión, criterios fijados antes de puntuar y prueba de sensibilidad hecha.

## Conexiones
Antes: `clasificador-de-problemas` si no está claro que sea un problema analizable. Después: `procedimiento-operativo` para que la corrección quede fija; `memo-de-decision` para llevar la elección a dirección.
