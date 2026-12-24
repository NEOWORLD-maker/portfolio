# Cómo comprobar Portfolio

Desde la raíz, con Python 3.10+ y Node.js 22+, sin claves ni paquetes externos.

```sh
python tests/catalogo.py
python tests/automatizaciones.py
node tests/herramientas.cjs
cd proyectos/neoenterprise
python -m py_compile server.py
python -m unittest -v test_presupuesto test_documentos
```

El catálogo comprueba nombres y enlaces. La prueba de automatizaciones busca conexiones, claves y datos reales en las plantillas de Make y calcula sus fórmulas con datos ficticios, sin conectarse a Make. Node ejecuta las funciones de los seis HTML y simula los controles de validación. Python usa clientes simulados y documentos de prueba. Estas comprobaciones no miden la calidad de las respuestas de un proveedor real.

## En cada PR

GitHub ejecuta en cada PR las pruebas del catálogo, las herramientas, NeoChat, NeoEnterprise y las páginas web ([workflow](../.github/workflows/pruebas.yml)). Las de NeoEnterprise Claude Edition aún no están en ese workflow: pásalas en local.

## Suite completa

Desde la raíz, ejecuta `python tests/comprobar.py` con Node.js 22+, Playwright para Node con Chromium y las dependencias de los tres asistentes en un entorno virtual:

```sh
pip install -r proyectos/neochat/requirements.txt -r proyectos/neoenterprise/requirements.txt -r proyectos/neoenterprise-claude/requirements.txt
```

Incluye las pruebas de los modos demo de NeoChat y NeoEnterprise, las de NeoEnterprise Claude Edition y las de NeoRetail, sin claves ni gasto. Para instalar el navegador de pruebas sin modificar el manifiesto del proyecto, usa `npm install --no-save --package-lock=false playwright` y `npx playwright install chromium`. También puedes definir CHROME_BIN con la ruta del ejecutable de Chrome.

El navegador usa ejemplos locales, bloquea solicitudes HTTP y comprueba la importación, la recuperación, los céntimos del CSV y los componentes de escenarios y costes de forma aislada. Para probarlos en la app abre «Comparar escenarios» en NeoEnterprise o el tope de gasto de NeoChat. Los costes de respuestas visibles no incluyen necesariamente las tareas auxiliares.

[Casos de evaluación de las skills](../skills/evaluacion.md) · [NeoRetail](../proyectos/neoretail/)

## Tesorería en 13 semanas

Abre una copia local de [Tesorería](../herramientas/tesoreria-13-semanas/index.html) y pulsa **Cargar ejemplo**. Guarda antes cualquier trabajo propio. Son datos ficticios.

| Comprobación | Resultado esperado |
|---|---:|
| Saldo de partida | 28.000 € |
| Primera semana | 33.500 € |
| Mínimo | 10.600 € en la semana 8 |
| Semanas por debajo de 15.000 € | 2 (8 y 12) |
| Saldo final | 21.400 € |

Usa coma decimal. Un punto entre grupos de tres cifras indica miles en formato español. Si guardaste decimales como `1.500` para indicar uno y medio, cámbialos a `1,5`. Un aviso junto a la cifra muestra cómo se interpreta un punto ambiguo. Se acepta también `1,500.00`. Prueba a escribir `12abc` y verifica que se marque el campo y se bloquee la exportación hasta corregirlo.

## Evaluar una skill

Para [previsión de tesorería](../skills/finanzas/prevision-de-tesoreria/SKILL.md), entrega las filas del ejemplo sin mostrar los saldos calculados. Pide la caja semanal, el mínimo y qué semanas incumplen el colchón. Compara los resultados con la tabla anterior.

1. Usa la misma versión de modelo, parámetros y datos con la skill y sin ella, en conversaciones nuevas. Repite al menos tres veces por condición.
2. Guarda respuestas y mide tiempo hasta una entrega correcta, incluyendo correcciones. Registra errores y coste.
3. Puntúa de 0 a 10 cada criterio y conserva las evidencias. Ponderación propuesta para nuevas evaluaciones: precisión 30 %, tiempo ahorrado 25 %, mejora frente al control 20 %, consistencia 15 % y facilidad de uso 10 %.
4. Publica el número de casos, los fallos y los resultados de ambas condiciones junto a la nota. Las notas actuales del catálogo son opiniones editoriales previas a este protocolo.

## NeoEnterprise

La aplicación comprueba el tamaño y las partes principales de DOCX, PPTX y XLSX, así como las marcas inicial y final de PDF. Esto puede detectar archivos truncados. No verifica la exactitud de las cifras, la validez de cada fórmula ni la vigencia de una convocatoria. Contrasta los datos con los originales y revisa los enlaces antes de tomar decisiones.

El presupuesto GPT usa los precios locales, el contexto conocido, una estimación de texto y 4096 tokens por adjunto. Si se interrumpe una respuesta sin métricas finales, se estima la entrada y el texto visible. Parte del consumo puede quedar fuera del cálculo. El margen del 25 % se aplica a la entrada nueva estimada. Con la tarifa local de 8 dólares por millón, 200.000 tokens previos reservan 1,60 dólares sin anticipar descuentos de caché. Es una reserva para planificar el turno, no un cargo adicional. Las conversaciones antiguas sin registro de contexto recuperan ese dato tras la siguiente respuesta.
