# NeoRetail

Abre [index.html](index.html) localmente. Funciona sin conexión y sin instalar nada. El ejemplo ficticio tiene tres tiendas y seis meses: en junio de 2026 suma 84.000 € en ventas y la mayor brecha es Sur, con 5.500 € por debajo del objetivo.

## Importar datos

Selecciona **Importar o pegar datos** y abre un archivo de Excel (`.xlsx`), abre un CSV separado por punto y coma o pega las celdas. Pon una fila por tienda y mes, con cifras no negativas y la misma moneda.

| Columna | Contenido |
|---|---|
| Tienda | Nombre, sin punto y coma si usas CSV |
| Ventas, Coste, Objetivo | Importes. El coste es el de la mercancía vendida y el objetivo debe ser mayor que cero |
| Tickets, Unidades, Visitas | Números enteros |
| Horas | Horas trabajadas |
| Mes (opcional) | Fecha de Excel, `2026-01`, `01/2026`, `15/01/2026` (día primero) o `ene-26` |

Las columnas pueden ir en cualquier orden y las que sobran se ignoran. En Excel se usa la primera hoja visible con estas columnas, que pueden empezar bajo un título. Los importes con más de dos decimales se redondean. Las fórmulas usan el último resultado guardado. No borres los datos originales: NeoRetail no los guarda y al recargar vuelve el ejemplo.

## Leer el informe

- **Mes** elige el periodo de las tarjetas, las barras y la tabla por tienda, y lo compara con el mes anterior. «Todos los meses» suma el periodo completo. Si las tiendas no son las mismas en ambos meses, avisa.
- **Evolución por meses** muestra ventas y objetivo, conversión, ticket medio y margen bruto, del total o de una tienda. Un mes sin datos deja un hueco. Los gráficos se recorren con el ratón o con las flechas del teclado, y sus cifras están también en una tabla.

El ticket divide ventas entre tickets y la conversión divide tickets entre visitas. El margen bruto resta coste de mercancía a las ventas y divide el resultado entre ventas. Los ratios globales se calculan sobre totales. No se modelan devoluciones netas negativas, estacionalidad ni causalidad.

## Seguridad y límites

Los archivos se leen en el navegador y se tratan como datos no fiables. La página no carga recursos externos ni librerías, y su política de seguridad bloquea las conexiones. No se ejecutan fórmulas, macros ni enlaces. Los nombres se muestran como texto. No exporta archivos.

Se admiten hasta 5 MB por archivo, 25 MB descomprimidos, 5.000 filas y 60 meses. No se admiten `.xls` antiguos ni libros con contraseña. Abrir XLSX necesita Chrome o Edge 103, Firefox 113, Safari 16.4 o posteriores. En otros navegadores puedes pegar las celdas.

## Pruebas

Con Node y Playwright, desde la raíz: `node proyectos/neoretail/pruebas.cjs`.

![Panel de ejemplo](captura.png)
