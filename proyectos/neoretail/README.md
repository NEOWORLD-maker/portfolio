# NeoRetail

Abre [index.html](index.html) localmente. El ejemplo ficticio suma 84.000 € en ventas y la mayor brecha es Sur, con 5.500 € por debajo del objetivo.

Selecciona **Importar o pegar datos**. Copia desde Excel las columnas con la cabecera exacta del ejemplo o usa un CSV UTF-8 sencillo con punto y coma, sin comillas ni separadores dentro de los nombres. No se admite XLSX directamente. Pega una fila por tienda, con cifras no negativas del mismo periodo y moneda.

El ticket divide ventas entre tickets y la conversión divide tickets entre visitas. El margen bruto resta coste de mercancía a las ventas y divide el resultado entre ventas. Los ratios globales se calculan sobre totales. No se modelan devoluciones netas negativas, estacionalidad ni causalidad. Los datos no se guardan al cerrar.

![Panel de ejemplo](../../assets/neoretail.png)
