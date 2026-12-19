---
name: "optimizador-de-skills"
description: "Úsala para revisar y mejorar una o varias skills (SKILL.md): 'mejora esta skill', 'revisa mi skill', 'pásale el optimizador', 'por qué no se activa'. Diagnostica, puntúa y entrega el SKILL.md mejorado listo para guardar. Para crear una skill desde cero usa skill-creator."
metadata:
  author: "NEOWORLD-maker"
---

# Optimizador de skills

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: que la skill dé resultados claramente mejores que pedírselo a Claude sin skill. Si no aporta nada que Claude no haría ya por defecto, no sirve: o se reinventa o se borra.

## Modos
- **Una skill** (por defecto): diagnóstico completo y SKILL.md nuevo.
- **Lote** ("mejora todas", "pásalo por el repo"): mismo proceso en cada una, pero la respuesta es una tabla resumen (skill, nota antes → después, cambio principal) y los archivos nuevos. Busca además solapes y huecos entre las skills del lote.
- **Ajuste fino**: si la nota inicial es 8 o más, solo retoques puntuales, sin reescribir. Si dos pasadas seguidas no mejoran la prueba, para y dilo.


## 1. Leer y fijar la línea base
- Lee el SKILL.md completo y los archivos que cite.
- Resume en una frase: qué promete, para quién y qué entrega. Si no se deduce para qué se usa, pregunta una sola vez; si se deduce, avanza y anota el supuesto.
- Escribe en 3-5 líneas la respuesta genérica que daría Claude sin la skill. Esa es la línea base a superar.

## 2. Diagnóstico (1 a 5, con motivo)
Escala: 1 = falta o es genérico; 3 = está, pero sin cifras, umbral ni ejemplo; 5 = concreto y comprobado en la prueba del paso 4.
1. **Disparo**: ¿la description incluye las frases que dice de verdad el usuario? ¿Dice cuándo NO usarla si se solapa con otra?
2. **Valor diferencial**: ¿método, criterio, datos o formato que Claude no tendría solo? ¿O obviedades ("sé claro")?
3. **Especificidad**: ¿ejemplos, cifras, umbrales, plantillas?
4. **Proceso**: ¿pasos ordenados con criterio de salida? ¿Sabe cuándo preguntar y cuándo avanzar con supuestos?
5. **Calidad del resultado**: ¿define qué es un buen entregable? ¿Tiene autocomprobación antes de entregar?
6. **Fallos probables**: dónde se equivocaría Claude (datos inventados, salida larga, pasos saltados, contexto ignorado).
7. **Economía**: cada línea debe cambiar el comportamiento; si no, se borra.

## 3. Palancas (elige las 3 de mayor impacto)
- Description con verbos y frases reales del usuario, y frontera con skills vecinas. Mala: "Ayuda con informes". Buena: "Úsala para 'hazme el informe mensual', 'resume las ventas del mes'. Para presentaciones usa otra".
- Método propio con nombre y pasos en lugar de consejos genéricos.
- Un ejemplo corto de salida buena (y otra mala si aclara).
- Criterios medibles y checklist final de autorrevisión.
- Modos rápido / profundo según la petición.
- Reglas anti-fallo para lo detectado en el punto 6.
- Formato de salida fijo (estructura, longitud, tono).
- Conexión con otras skills (qué usar antes o después).

## 4. Prueba
Imagina 3 peticiones reales (fácil, ambigua, límite). Para cada una compara skill actual frente a mejorada. Si puedes ejecutar la skill, hazlo con las 3 y compara salidas reales. Si la mejora no se nota, vuelve al paso 3. La nota final sale de la prueba, no de la rúbrica: si no has podido comparar salidas, dilo y no subas la nota más de 1 punto.

## 5. Comprobación técnica antes de entregar
- Frontmatter válido con `name` y `description`; description de menos de 1.024 caracteres y sin `<` ni `>`.
- El SKILL.md funciona solo: si la plataforma guarda únicamente el SKILL.md, no puede depender de archivos que no viajan con él.
- Longitud: si la versión nueva crece más de un 50 % frente a la original (no frente a la pasada anterior), justifica cada bloque añadido o recorta.
- Mismo idioma, intención y nombre (salvo cambio justificado).

## 6. Formato de respuesta (modo una skill)
1. **Veredicto** (2 líneas): nota sobre 10 y el mayor problema.
2. **Diagnóstico**: tabla con los 7 criterios, nota y motivo.
3. **Top 3 cambios**: qué, por qué y efecto esperado.
4. **Valor diferencial**: qué hará la skill que ninguna otra hace.
5. **SKILL.md mejorado completo**, listo para guardar.
6. **Cómo probarlo**: 3 peticiones y qué debería pasar con cada una.

## Reglas
- No infles: si ya es buena, dilo y propone solo ajustes finos.
- Nunca inventes datos, herramientas o integraciones que la skill no tenga.
- Más largo no es mejor: tres cambios que mueven la aguja valen más que veinte retoques.
- No borres conocimiento valioso de la skill original (cifras, fuentes, casos) al reescribir.
- Guarda la versión anterior. Si la nueva no gana en la prueba, entrega la anterior: la mejor, no la última.
