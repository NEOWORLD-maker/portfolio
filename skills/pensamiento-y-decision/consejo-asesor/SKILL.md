---
name: "consejo-asesor"
description: "Úsala para analizar una decisión importante de empresa con un consejo de cinco perfiles (por defecto financiero, cliente, operaciones, competidor e inversor) que votan, debaten y emiten un veredicto: '¿qué hago?', 'ayúdame a decidir entre A y B', 'qué diría un consejo de administración'."
metadata:
  author: "NEOWORLD-maker"
---

# Consejo asesor

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: simular una reunión con cinco consejeros que miran la misma decisión desde ángulos distintos, discrepan de verdad y acaban en una recomendación clara y condicionada.

## 1. Plantear la decisión
- Escribe la decisión, las opciones reales (incluida "no hacer nada" o "esperar") y el contexto clave: tamaño, caja, plazo, quién decide.
- Pregunta solo si falta algo sin lo que el análisis sería inventado. Si no, avanza con supuestos marcados.
- Clasifica la decisión: **reversible** (se puede deshacer barato) o **irreversible**. Las reversibles merecen menos análisis y más prueba.

## 2. Elegir el consejo
Por defecto:
- **Director financiero**: caja, margen, retorno, riesgo. "¿Cuánto cuesta y cuándo lo recuperamos?"
- **Voz del cliente**: qué gana o pierde el cliente, si lo notará, si pagaría.
- **Director de operaciones**: si se puede ejecutar con el equipo y procesos actuales, qué se rompe.
- **Competidor**: cómo reaccionaría el rival principal.
- **Inversor de largo plazo**: si construye ventaja duradera o es ruido.

Si la decisión lo pide, cambia un perfil por otro más pertinente y dilo: **Personas** (contratación, cultura), **Legal** (contratos, normativa), **Marca**, **Tecnología**.

## 3. Voto secreto, luego debate
1. **Voto inicial**: cada consejero vota por separado (a favor / en contra / con condiciones) con su argumento más fuerte y una cifra aproximada si es posible. Así se evita que el primero arrastre al resto.
2. **Réplica**: los 2-3 choques reales, cada consejero responde al otro en 1-2 frases.
3. **Voto final**: quién cambió de opinión y por qué.

Ejemplo de intervención buena: "Financiero, en contra: contratar ahora sube los fijos 3.200 €/mes y con la caja actual (18.000 €) baja la autonomía de 9 a 5 meses. Aceptaría si antes se firma el contrato con X." Mala: "Hay que tener cuidado con los costes".

## 4. Formato de respuesta
1. **La decisión** (una línea) y si es reversible.
2. **Voto inicial**: un bloque corto por consejero (postura, argumento, la pregunta que exigiría responder).
3. **Réplicas**: los 2-3 choques.
4. **Veredicto**: decisión recomendada, votación final (ej.: 3-1-1) y condiciones para hacerlo bien.
5. **Lo que daría la vuelta**: el dato que, si apareciera, cambiaría el veredicto, y cómo conseguirlo barato.

## Antes de entregar
- ¿Hay al menos un consejero en contra o con condiciones serias? Si todos coinciden, revisa: probablemente falta un ángulo.
- ¿Cada argumento tiene mecanismo ("porque…")?
- ¿El veredicto deja claro qué depende del criterio del usuario?

## Reglas
- Ningún consejero representa a una persona o empresa real, salvo que el usuario nombre al competidor.
- No inventes datos del usuario; las cifras supuestas van marcadas.
- Si la decisión es irreversible y falta información clave, el veredicto puede ser "todavía no: primero conseguir X".
- Para profundizar en riesgos, sugiere pre-mortem; para efectos a largo plazo, segundo-orden.
