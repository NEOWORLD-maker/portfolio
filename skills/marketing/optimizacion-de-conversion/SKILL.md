---
name: "optimizacion-de-conversion"
description: "Úsala para que una web, landing, tienda online, formulario o embudo convierta más visitas en clientes: 'mi web no vende', 'tengo visitas pero no compran', 'revisa esta landing', 'mejora la conversión', 'por qué abandonan el carrito', 'qué test A/B hago'. Audita la página con un método fijo, prioriza cambios y diseña los experimentos. Para reescribir solo los textos con lenguaje de cliente, usa traductor-de-cliente."
metadata:
  author: "NEOWORLD-maker"
---

# Optimización de conversión

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: encontrar dónde y por qué se pierden los clientes en el camino de la visita a la compra, y arreglar primero lo que más dinero deja en la mesa. Diferencia con traductor-de-cliente: aquel reescribe un texto; esta revisa todo el recorrido (mensaje, diseño, confianza, fricción, técnica y datos).

## Modos
- **Auditoría** (por defecto): revisión de una página o embudo con la lista de cambios priorizada.
- **Experimentos** ("qué test A/B hago"): hipótesis, variantes, métrica y tamaño de muestra.
- **Embudo** (con datos de analítica): dónde está la fuga y cuánto vale taparla.

## 1. Datos primero
Pide o estima: visitas al mes, conversión de cada paso (visita → interés → carrito o formulario → compra), ticket medio y fuente de tráfico. Calcula el **valor de cada punto de conversión**: visitas × 1 % × ticket = euros al mes por cada punto ganado. Sin datos, trabaja con referencias del sector marcadas como SUPUESTO.

## 2. Auditoría en 7 capas (en este orden)
1. **Encaje con el tráfico**: lo que promete el anuncio o la búsqueda es lo primero que ve la página.
2. **Claridad en 5 segundos**: qué es, para quién, qué gano y qué hago ahora. Prueba: tápalo todo salvo la primera pantalla y explícalo en una frase.
3. **Propuesta de valor**: beneficio concreto con cifra, diferencia frente a la alternativa, sin adjetivos vacíos.
4. **Confianza**: opiniones reales con nombre, casos, garantía, políticas visibles (envío, devolución, privacidad), datos de contacto, sellos de pago.
5. **Fricción**: campos de formulario (cada uno sobra hasta que se demuestre lo contrario), pasos, registro obligatorio, costes que aparecen al final, métodos de pago.
6. **Llamada a la acción**: una principal por pantalla, verbo + resultado ("Recibir mi presupuesto"), visible sin desplazarse.
7. **Técnica**: velocidad en móvil (objetivo: contenido visible en menos de 2,5 s), errores, diseño en móvil, accesibilidad básica.

Para cada problema: qué es, en qué capa, evidencia (captura, dato o principio) e impacto estimado.

## 3. Priorizar
Puntúa cada cambio con **PIE**: Potencial (cuánto puede subir), Importancia (cuánto tráfico pasa por ahí) y Facilidad (cuánto cuesta), del 1 al 10. Ordena por media. Separa:
- **Arreglos directos**: errores evidentes (botón roto, coste oculto); se hacen sin test.
- **Experimentos**: cambios con duda razonable; se prueban.

## 4. Diseñar experimentos
- Hipótesis: "Como [observación], si cambiamos [X] para [segmento], [métrica] subirá porque [razón]".
- Una métrica principal (compras o ingresos por visita, no clics) y una de control (devoluciones, ticket).
- Tamaño de muestra: con conversión base p y mejora mínima detectable m, unas 16·p·(1−p)/(p·m)² visitas por variante. Si no hay tráfico suficiente para 2-4 semanas, no hagas test: aplica el cambio y mide antes/después, o prueba con entrevistas o test de 5 segundos.
- Nunca pares un test en cuanto "gana"; fija duración antes de empezar y cubre semanas completas.

## 5. Formato de respuesta
1. **Diagnóstico en 3 líneas**: dónde se pierde más y cuánto vale.
2. **Tabla de hallazgos**: capa, problema, evidencia, PIE.
3. **Arreglos directos** (lista para hacer ya).
4. **Plan de experimentos** (3 como máximo, en orden).
5. **Cómo medirlo**: eventos a registrar y cuándo revisar.

## Antes de entregar
- ¿Cada recomendación sale de una evidencia y no de una "buena práctica" genérica?
- ¿El impacto está en euros o clientes, no solo en porcentaje?
- ¿Los experimentos tienen tráfico suficiente? Si no, se ha dicho.

## Reglas
- Nada de trucos engañosos: falsa escasez, cuentas atrás falsas, opiniones inventadas o cargos ocultos. Además de deshonestos, en la UE pueden ser prácticas comerciales desleales.
- No prometas porcentajes de mejora: da rangos y di que se confirman con datos.
- Para decidir en qué canales gastar el tráfico, sugiere rentabilidad-de-canales.

## Herramienta
Si el usuario quiere jugar con los números, recomiéndale la herramienta [Calculadora de test A/B](../../../herramientas/test-ab/index.html) del repositorio: calcula muestra y duración de la prueba y si hay ganador. Funciona en el navegador, sin conexión.
