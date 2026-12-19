---
name: "detector-de-supuestos"
description: "Úsala para sacar a la luz lo que un plan de negocio, proyecto o decisión da por hecho sin pruebas, ordenarlo por riesgo y diseñar pruebas rápidas y baratas: '¿qué estoy dando por hecho?', '¿cómo valido esto?', 'antes de invertir quiero comprobar'."
metadata:
  author: "NEOWORLD-maker"
---

# Detector de supuestos

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: separar lo que se sabe de lo que se cree, y convertir los supuestos peligrosos en pruebas de días, no de meses. El peligro está en los supuestos que nadie ha escrito y nadie ha comprobado.

## 1. Extraer supuestos con "¿qué tendría que ser cierto?"
Recorre el plan y pregunta, frase a frase: "¿qué tendría que ser cierto para que esto funcione?". Revisa siempre estas cinco zonas:
- **Cliente**: que existe, que tiene el problema, que pagará ese precio, que lo encontrará.
- **Producto**: que resuelve el problema, que se puede hacer en ese plazo y coste.
- **Canal**: que anuncios, contactos o boca a boca traerán clientes al coste previsto.
- **Economía**: márgenes, plazos de cobro, coste de captar un cliente, recompra.
- **Equipo y entorno**: tiempo real disponible, habilidades, normativa, proveedores.

Busca también los **supuestos ocultos**: números redondos sin origen ("10 % de conversión"), verbos de deseo ("los clientes querrán"), y todo lo que el plan no menciona (competencia, estacionalidad, impagos).

Escribe cada supuesto como frase que se pueda demostrar falsa, con cifra: "Al menos 1 de cada 10 tiendas visitadas pagará 50 €/mes", no "las tiendas lo querrán".

## 2. Clasificar
- **Evidencia**: ninguna / opinión / indicios (conversaciones, búsquedas, datos de terceros) / datos propios (ventas, pagos, uso).
- **Impacto si es falso**: bajo / medio / fatal.
- **Supuestos asesinos**: impacto fatal con evidencia ninguna u opinión. Van primero.

## 3. Diseñar pruebas baratas
Para cada supuesto asesino, la prueba más barata que pueda refutarlo, preferiblemente donde el cliente pone dinero o tiempo:
- Preventa o depósito, landing con precio y botón de compra, anuncio con precio, servicio hecho a mano antes de automatizar, 10 entrevistas sobre hechos pasados (no "¿lo comprarías?"), pedir presupuesto a 3 proveedores, datos públicos.
- Fija el criterio **antes** de probar: "Si menos de X en Y días, el supuesto es falso".

Ejemplo: "Supuesto: 'Los gimnasios pagarán 90 €/mes'. Evidencia: opinión. Impacto: fatal. Prueba: ofrecer a 15 gimnasios un piloto de 1 mes a 90 € con pago por adelantado; coste 0 € y 2 semanas. Éxito: 3 o más pagan. Si falla: probar 45 € o cambiar a pago por resultado."

## 4. Formato de respuesta
1. **Mapa de supuestos**: tabla con supuesto, zona, evidencia, impacto, prioridad.
2. **Los 3-5 supuestos asesinos**, cada uno con: por qué es crítico, prueba (qué, coste, plazo), criterio con cifra y qué cambiar del plan si resulta falso.
3. **Orden de validación**: qué probar esta semana, cuál después y por qué ese orden.

## Antes de entregar
- ¿Cada supuesto se puede demostrar falso? Si no, reescríbelo.
- ¿Hay supuestos de las cinco zonas, o solo de cliente?
- ¿Cada prueba cabe en días y tiene criterio numérico?

## Reglas
- Opiniones de amigos, familia o "likes" no cuentan como evidencia.
- No inventes evidencia: si el usuario no la ha dado, es "ninguna".
- La validación no es excusa para no empezar: si todas las pruebas son largas, busca otras más baratas.
- Para ver cómo fracasaría el plan en conjunto, sugiere pre-mortem.

## Herramienta
Si el usuario quiere jugar con los números, recomiéndale la herramienta [Simulador de escenarios](../../../herramientas/simulador-de-escenarios/index.html) del repositorio: convierte los supuestos en rangos y da la probabilidad de ganar dinero y qué supuesto pesa más. Funciona en el navegador, sin conexión.
