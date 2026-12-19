---
name: "revision-de-artifact"
description: "Úsala SIEMPRE antes de entregar un artifact, y cuando el usuario diga 'revísalo', 'pruébalo', 'algo falla', 'en el móvil se ve mal' o 'déjalo perfecto'. Lo abre de verdad si hay navegador (capturas en 3 anchos, consola, clics), lo puntúa con una rúbrica de 9 puntos, corrige lo grave y repite hasta superar el umbral."
metadata:
  author: "NEOWORLD-maker"
---

# Revisión de artifact

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: que lo que se entrega se haya visto funcionar, no solo escrito. Un modelo que no mira su resultado entrega botones muertos, texto desbordado en móvil y errores de consola. Esta skill cierra el ciclo: ver, puntuar, corregir, volver a ver.

## 1. Abrirlo de verdad (si se puede)
Si hay navegador sin interfaz (Playwright o Chrome) o herramienta de navegador:
- Capturas a **375, 768 y 1440 px** de ancho, página completa.
- Errores y avisos de consola, y peticiones que fallan.
- Clic en cada botón, enlace y pestaña; escribe en cada campo; abre y cierra cada diálogo.
- Mira las capturas tú mismo antes de puntuar.

Guion mínimo con Playwright (Node):
```js
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); const errores = [];
  p.on('console', m => m.type() === 'error' && errores.push(m.text()));
  p.on('pageerror', e => errores.push(e.message));
  await p.goto('file:///ruta/index.html');
  for (const w of [375, 768, 1440]) {
    await p.setViewportSize({ width: w, height: 900 });
    await p.screenshot({ path: `captura-${w}.png`, fullPage: true });
    const desborda = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    console.log(w, desborda ? 'SCROLL HORIZONTAL' : 'ok');
  }
  console.log(errores.length ? errores : 'consola limpia'); await b.close();
})();
```
Si `require('playwright')` falla, prueba `NODE_PATH=$(npm root -g)` o la herramienta de navegador disponible. Si no hay navegador, haz **revisión estática** (lee el código completo siguiendo cada acción del usuario) y dilo en la entrega: "revisado leyendo el código, no en navegador".

## 2. Rúbrica (0 = falla, 1 = aceptable, 2 = bien)
1. **Cumple el brief**: cada criterio de aceptación, uno a uno.
2. **Prueba de 5 segundos**: lo principal se entiende sin leer.
3. **Jerarquía**: un solo elemento domina; la acción principal se ve sin buscar.
4. **Coherencia visual**: todo sale de las variables; mismos radios, espacios y alineaciones.
5. **Contenido y estados**: sin relleno; vacío, error y extremos resueltos.
6. **Móvil**: sin scroll horizontal a 375 px; objetivos táctiles de 44 px o más; nada tapado.
7. **Accesibilidad**: contraste 4,5:1; todo con teclado; foco visible; campos con etiqueta.
8. **Robustez**: consola limpia; entradas absurdas (−5, 0, 999999999, vacío, texto con emoji) no rompen nada.
9. **Rendimiento y pulido**: responde sin esperas visibles; sin saltos de maquetación al cargar.

**Umbral de entrega**: 15/18 o más y **ningún 0**. Si no se llega, corrige los 3 problemas de mayor impacto y repite la revisión. Máximo 3 vueltas; si tras la tercera sigue sin llegar, entrega diciendo qué falta y por qué.

## 3. Clasificar lo encontrado
- **Bloqueante**: algo no funciona, se pierde información, pantalla en blanco, ilegible. Se corrige siempre.
- **Importante**: se ve roto en móvil, contraste insuficiente, estado sin resolver. Se corrige antes de entregar.
- **Pulido**: alineaciones, microcopias, animaciones. Se corrige si hay margen.

## 4. Qué decir al entregar
3 líneas como máximo, sin repetir la rúbrica entera:
- Cómo se revisó (navegador en 3 anchos / lectura de código).
- Nota final y qué se corrigió en la revisión.
- Límites conocidos (ej.: "con más de 5.000 filas el filtro tarda").
Nunca digas que algo está probado si no lo has probado.

## Antes de entregar
- ¿He mirado las capturas o seguido el código acción por acción, no solo releído?
- ¿Cada criterio del brief tiene un sí comprobado?
- ¿Ningún 0 en la rúbrica?
- ¿La nota de entrega dice cómo se revisó?

## Conexiones
Comprueba lo que fijaron **brief-de-artifact**, **direccion-de-arte**, **contenido-y-estados** e **ingenieria-de-artifact**. Si la nota baja por diseño, vuelve a direccion-de-arte; si baja por fallos, a ingenieria-de-artifact.
