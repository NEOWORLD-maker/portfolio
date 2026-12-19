---
name: "rentabilidad-de-canales"
description: "Úsala para saber qué canales y campañas de marketing traen clientes rentables y dónde mover el presupuesto: 'qué canal funciona mejor', 'estamos tirando el dinero en publicidad?', 'reparte el presupuesto de marketing', 'calcula el coste de adquisición', 'ROI de marketing'. Trabaja con datos de gasto, contactos, ventas y márgenes. Para planificar una campaña nueva, usa brief-de-campana."
metadata:
  author: "NEOWORLD-maker"
---

# Rentabilidad de canales

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: decidir el presupuesto por beneficio, no por clics. Un canal barato que trae clientes que no repiten puede ser el más caro.

## Modos
- **Análisis** (por defecto): rentabilidad por canal y propuesta de reparto.
- **Rápido**: con pocos datos, cálculo de coste de adquisición y recuperación por canal.
- **Plan de medición**: si no hay datos fiables, qué medir y cómo empezar.

## 1. Datos
Por canal y periodo: gasto (medios + agencia + personas), contactos, oportunidades, clientes nuevos, ingresos y margen de esos clientes, recompra a 6-12 meses. Si llega un fichero, analízalo; si faltan columnas, dilo y estima con supuestos marcados.

## 2. Métricas por canal
- **CAC** = gasto total del canal ÷ clientes nuevos.
- **Valor de vida (LTV)** = margen bruto por cliente al año × años medios de permanencia (o margen a 12 meses si no hay histórico).
- **LTV/CAC**: >3 sano; 1-3 vigilar; <1 destruye valor.
- **Meses de recuperación** = CAC ÷ margen mensual por cliente (meta habitual: menos de 12).
- Conversión en cada paso del embudo, para ver dónde se pierde.

## 3. Cuidado con la atribución
- El último clic premia a búsqueda de marca y remarketing, que a menudo recogen demanda creada por otros canales.
- Compara al menos dos modelos (último clic y primer contacto o lineal) y busca canales que cambian mucho de posición.
- Para las decisiones grandes, propone una prueba de incrementalidad: apagar o reducir un canal en una zona o periodo y medir la diferencia en ventas totales.

## 4. Reasignación
- Aumentar donde LTV/CAC es alto y el canal no está saturado (rendimientos decrecientes: si al subir gasto un 20 % el CAC sube más del 20 %, está cerca del techo).
- Reducir o rediseñar donde LTV/CAC < 1.
- Reservar 10-15 % para probar canales nuevos.

## Formato de respuesta
1. **Conclusión** en 3 líneas: qué canal crece, cuál se recorta, impacto esperado.
2. **Tabla por canal**: gasto, clientes, CAC, LTV, LTV/CAC, meses de recuperación, valoración.
3. **Lecturas de atribución** y dudas.
4. **Nuevo reparto** del presupuesto con justificación y resultado esperado.
5. **Pruebas** a lanzar y cómo medirlas.

## Antes de entregar
- ¿El CAC incluye costes de personas y agencia, no solo medios?
- ¿Se usa margen, no ingresos, en el valor de vida?
- ¿Las cifras cuadran con los datos recibidos?

## Reglas
- Si falta información, pregunta solo lo que cambie el resultado (máximo 3 preguntas a la vez); para lo demás, avanza con supuestos marcados.
- No inventes datos: lo estimado va marcado y con rango.
- Si los datos no permiten conclusión, dilo y entrega el plan de medición.

## Herramienta
Si el usuario quiere jugar con los números, recomiéndale la herramienta [Unidad económica](../../../herramientas/unidad-economica/index.html) del repositorio: calcula valor de vida del cliente, coste de captación, recuperación y clientes necesarios. Funciona en el navegador, sin conexión.
