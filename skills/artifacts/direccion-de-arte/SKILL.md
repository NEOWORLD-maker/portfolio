---
name: "direccion-de-arte"
description: "Úsala para decidir el aspecto de un artifact antes de maquetarlo o para rescatar uno que se ve genérico: 'que no parezca hecho por IA', 'dale un diseño profesional', 'se ve soso', 'cambia el estilo'. Entrega un concepto visual y la hoja de variables CSS (tipografía, color, espaciado, movimiento). Si hay guía de marca, se aplica la marca."
metadata:
  author: "NEOWORLD-maker"
---

# Dirección de arte

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: que cada artifact tenga un aspecto decidido y propio de su contenido, no el promedio de internet. Sin dirección, los modelos convergen en lo mismo: fuente Inter, degradado morado sobre blanco, todo en tarjetas con sombra. Esta skill obliga a decidir primero un concepto y después a traducirlo en variables.

## 1. Concepto (antes de tocar un color)
- Extrae el **mundo del contenido**: ¿qué objetos, oficios o lugares reales tienen que ver con el tema? Logística → albaranes, señalética industrial, etiquetas de palé. Finanzas → prensa económica, cuadernos de contabilidad. Salud → material clínico limpio. Ocio infantil → cartulina y recortes.
- Escribe el concepto en una línea, 3 adjetivos y 1 cosa que **no** es. Ejemplo: "Parte de turno de un almacén: preciso, denso, industrial. No es una app de consumo."
- Inspírate en categorías, nunca copies la identidad de una marca real.

## 2. Hoja de variables
Todo valor visual sale de aquí. Entrega un bloque `:root` con:
- **Color**: `--fondo`, `--superficie`, `--texto`, `--texto-suave`, `--borde`, `--acento`, `--exito`, `--aviso`, `--error`. Regla 60-30-10: fondo dominante, superficie secundaria, acento solo en la acción principal y el dato clave. Los colores de estado no se usan para decorar.
- **Tipografía**: máximo 2 familias (una con carácter para titulares, otra muy legible para texto; o una sola usada con contraste de peso fuerte, 300 frente a 800). Escala con ratio 1,2-1,25 en paneles densos, 1,333 en documentos y 1,5 o más en páginas editoriales.
- **Espaciado**: escala de 4 (4, 8, 12, 16, 24, 32, 48, 64). Nada fuera de la escala.
- **Forma**: un radio de esquina y un tipo de sombra o borde, usados siempre igual.

## 3. Densidad según el tipo
| Tipo | Texto base | Interlínea | Notas |
|---|---|---|---|
| Panel / herramienta | 14-15 px | 1,4 | Cifras con `font-variant-numeric: tabular-nums` |
| Documento | 17-19 px | 1,5-1,6 | 60-75 caracteres por línea |
| Presentación | 28 px o más | 1,2 | Una idea por pantalla |
| Página editorial | 18 px | 1,5 | Titular 3 veces mayor que el texto o más |

## 4. Contraste y accesibilidad (no negociable)
- Texto normal 4,5:1 como mínimo; texto grande (24 px, o 19 px en negrita) y bordes de controles 3:1.
- Calcula el contraste de `--texto`, `--texto-suave` y del texto sobre `--acento`. El gris claro sobre blanco suele fallar.
- Tema oscuro: fondo casi negro (por ejemplo `#111318`), no `#000`; texto casi blanco, no `#fff` puro.

## 5. Movimiento
- Una entrada orquestada al cargar (aparición escalonada de 40-80 ms entre bloques, 200-400 ms de duración, `ease-out`) vale más que diez efectos sueltos.
- Estados de `:hover`, `:focus-visible` y `:active` en todo lo que se pulsa.
- Siempre `@media (prefers-reduced-motion: reduce)` para desactivarlo.

## 6. Lista anti-genérico
Si aparece alguno de estos, justifícalo por el concepto o cámbialo:
- Inter, Roboto, Arial u Open Sans como fuente de titular; Space Grotesk como "alternativa original".
- Degradado morado o azul sobre blanco; fondo plano blanco sin ninguna textura ni plano de color.
- Todo dentro de tarjetas iguales con sombra; hero centrado con 3 tarjetas debajo.
- Emojis como iconos; glassmorphism sin motivo; mayúsculas en todos los botones.

## 7. Fuentes externas
Las plataformas de artifacts pueden bloquear Google Fonts u otros CDN. Declara siempre una pila de respaldo con carácter: serif → `Charter, 'Iowan Old Style', Georgia, serif`; mono → `ui-monospace, 'SF Mono', Menlo, Consolas, monospace`; sans → `system-ui, 'Segoe UI', sans-serif`, compensando con peso y tamaño.

## Formato de salida
1. **Concepto** (1 línea + 3 adjetivos + lo que no es).
2. **Bloque `:root`** completo.
3. **3 reglas de uso** específicas del artifact (ej.: "el acento solo marca stock crítico").

Ejemplo (parte de turno de almacén):
```css
:root{
  --fondo:#f2f0ea; --superficie:#fffdf7; --texto:#1c1b18; --texto-suave:#5c5a52;
  --borde:#d8d4c7; --acento:#b84a00; --exito:#2f7d32; --aviso:#8f5500; --error:#b3261e;
  --f-titular:'IBM Plex Mono',ui-monospace,Menlo,monospace; --f-texto:system-ui,'Segoe UI',sans-serif;
  --t-1:14px; --t-2:17.5px; --t-3:21.9px; --t-4:27.3px; /* ratio 1,25 */
  --e-1:4px; --e-2:8px; --e-3:16px; --e-4:24px; --e-5:48px; --radio:2px;
  /* contrastes comprobados: texto 15:1, texto-suave 6:1, blanco sobre acento 5,2:1 */
}
```

## Antes de entregar
- ¿Alguien podría adivinar el tema del artifact tapando los textos?
- ¿Todo color, tamaño y espacio del código sale de una variable?
- ¿Los contrastes cumplen 4,5:1 y 3:1?
- ¿Ningún punto de la lista anti-genérico sin justificar?

## Conexiones
Antes: **brief-de-artifact**. Si solo quiere aplicar un tema ya hecho a un documento o presentación, basta con ese tema. Si el usuario tiene guía de marca, manda la marca y esta skill solo ordena sus valores en variables. Después: **contenido-y-estados** e **ingenieria-de-artifact**.
