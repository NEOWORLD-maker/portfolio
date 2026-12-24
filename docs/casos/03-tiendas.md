# Caso 3. La tienda que no era la peor

> **Caso ficticio.** «Casa Brisal», sus cuatro tiendas, las cifras y el resultado de la prueba están inventados. No es un cliente ni un resultado real.

**Pregunta:** «Este mes no hemos llegado al objetivo. ¿Qué tienda arreglo primero y cómo?»

**Respuesta:** Puerto es la que más lejos queda, pero su caída viene de las obras de la calle. La que se puede corregir es Estación, que perdió 168 ventas por las tardes desde que se recortó un turno. Reponer 60 horas al mes cuesta 960 € y recupera unos 2.700 € de margen.

**Proyecto:** [NeoRetail](../../proyectos/neoretail/). **Skills:** [diagnóstico es / no es](../../skills/operaciones/diagnostico-es-no-es/SKILL.md) y [memo de decisión](../../skills/direccion/memo-de-decision/SKILL.md). **Herramientas:** [Test A/B](../../herramientas/test-ab/index.html) y [Matriz de decisión](../../herramientas/matriz-de-decision/index.html).

## 1. Qué dice el panel

| Tienda | Ventas | Objetivo | Desviación | Visitas | Conversión | Ticket medio |
|---|---:|---:|---:|---:|---:|---:|
| **Puerto** | 46.800 € | 52.000 € | **−5.200 €** | 5.850 | 20 % | 40 € |
| **Estación** | 30.240 € | 35.000 € | **−4.760 €** | 5.600 | 15 % | 36 € |
| Jardín | 39.900 € | 39.000 € | 900 € | 4.750 | 20 % | 42 € |
| Mercado | 33.600 € | 33.000 € | 600 € | 4.000 | 20 % | 42 € |

NeoRetail señala a Puerto y avisa de que se compare con el periodo anterior antes de intervenir. Eso cambia la lectura:

| Tienda | Ventas del mes anterior | Visitas | Conversión | Ticket medio |
|---|---:|---:|---:|---:|
| Puerto | 52.000 € | 6.500 | 20 % | 40 € |
| Estación | 36.288 € | 5.600 | 18 % | 36 € |
| Jardín | 39.480 € | 4.700 | 20 % | 42 € |
| Mercado | 33.180 € | 3.950 | 20 % | 42 € |

- **Puerto** pierde 5.200 €, todo por visitas: entra un 10 % menos de gente y compra igual que antes. La calle está cortada por obras hasta final de mes.
- **Estación** pierde 6.048 €, todo por conversión: entra la misma gente y compra menos. Son 168 ventas de 36 €.

Las obras se acaban solas. Lo de Estación, no.

## 2. Diagnóstico de Estación

**Enunciado:** en Estación, una parte de las visitas ha dejado de comprar.

| | ES | NO ES | Qué distingue |
|---|---|---|---|
| Qué | Baja la conversión (18 % a 15 %) | No bajan las visitas ni el ticket | Entran, pero se van sin comprar |
| Dónde | Estación | Puerto, Jardín y Mercado | Algo propio de esta tienda |
| Cuándo (hora) | Tarde: 18 % a 13,3 % (480 ventas de 3.600 visitas) | Mañana: sigue en 18 % (360 de 2.000) | La franja con más gente |
| Cuándo (fecha) | Desde el día 1 del mes | El mes anterior | Cambios de ese día |

**Cambios del día 1:** programa de caja nuevo en las cuatro tiendas, escaparate nuevo en toda la cadena, tienda rival a dos calles de Estación y turno de tarde con dos personas en lugar de tres (580 a 520 horas al mes).

| Causa posible | ¿Explica la tarde de Estación? | ¿Explica que no pase en lo demás? | Veredicto |
|---|---|---|---|
| Programa de caja nuevo | Sí | No. Está en las cuatro tiendas | Descartada |
| Escaparate nuevo | En parte | No. Es igual en toda la cadena | Descartada |
| Tienda rival | En parte | No. Bajarían las visitas y también la mañana | Poco probable |
| **Una persona menos por la tarde** | Sí. Más cola y menos atención | Sí. Solo cambió ahí | **La más probable** |

## 3. Comprobarlo antes de contratar

**Prueba:** devolver la tercera persona a las tardes de Estación durante dos semanas y comparar con las dos anteriores. La calculadora pide al menos 955 visitas por grupo para detectar una vuelta del 13,3 % al 18 %.

| | Visitas de tarde | Ventas | Conversión |
|---|---:|---:|---:|
| Dos semanas con dos personas | 1.800 | 240 | 13,3 % |
| Dos semanas con tres personas | 1.800 | 324 | 18 % |

**Resultado inventado para el caso:** la conversión vuelve a su nivel. La diferencia es de 4,7 puntos, con un intervalo del 95 % entre 2,3 y 7,0. Es difícil que sea casualidad, pero son semanas distintas y no un reparto al azar. Una campaña o el tiempo podrían influir, así que conviene seguir midiendo.

## 4. Memo de decisión

**Petición:** aprobar 60 horas más al mes en las tardes de Estación, por 960 € mensuales, durante tres meses y con revisión al final de cada uno.

**Opciones**, con un margen bruto del 45 % y un coste de 16 € por hora:

| Opción | Ventas recuperadas | Margen recuperado | Coste | Neto al mes |
|---|---:|---:|---:|---:|
| **Reponer 60 horas** | 168 | 2.722 € | 960 € | **1.762 €** |
| Mover horas de la mañana a la tarde | 84 | 1.361 € | 0 € | 1.361 € |
| Caja de autopago en alquiler | 84 | 1.361 € | 350 € | 1.011 € |
| No hacer nada | 0 | 0 € | 0 € | 0 € |

**Supuestos:** 16 € es el coste completo de una hora. Las opciones segunda y tercera recuperan la mitad. En una, la mañana empeoraría. En la otra, falla la atención y no solo la cola. Ninguna de las dos se ha probado.

**Matriz de decisión** (notas de 1 a 5):

| Criterio | Peso | Reponer horas | Mover horas | Autopago | Nada |
|---|--:|--:|--:|--:|--:|
| Beneficio mensual esperado | 9 | 5 | 3 | 3 | 1 |
| Certeza de que funciona | 8 | 4 | 2 | 2 | 1 |
| Rapidez de puesta en marcha | 6 | 4 | 5 | 2 | 5 |
| Facilidad de dar marcha atrás | 5 | 4 | 5 | 2 | 5 |
| Coste mensual | 4 | 2 | 5 | 4 | 5 |
| **Nota sobre 100** | | **81** | 74 | 51 | 58 |

**Recomendación:** reponer las horas. Gana por 7 puntos, una ventaja moderada. Si el coste mensual pesara el doble, ganaría mover horas de la mañana, que es el plan B si no hay presupuesto.

**Riesgos:**

| Riesgo | Señal | Respuesta |
|---|---|---|
| La mejora era de esas dos semanas | La conversión de tarde baja del 16 % | Revisar el diagnóstico |
| La tienda rival empieza a notarse | Bajan las visitas, no la conversión | Es otro problema: tratarlo aparte |
| Las horas acaban en otras tareas | Más horas y la misma cola | Fijar el puesto de la tercera persona |

**Qué haría cambiar la decisión:** las horas se pagan con 60 ventas recuperadas al mes, de las 168 perdidas. Por debajo de esa cifra, se retiran.

**Reversibilidad:** alta. Son horas a tres meses, no una contratación fija ni una compra.

**Puerto:** no se toca la plantilla. Se comprueba si las visitas vuelven el mes siguiente al fin de las obras. Si no vuelven, se abre su propio diagnóstico.

## Repítelo

En NeoRetail, pulsa **Importar o pegar datos** y pega el mes actual:

```text
Tienda;Ventas;Tickets;Unidades;Visitas;Horas;Coste;Objetivo
Puerto;46800;1170;2340;5850;620;25740;52000
Estación;30240;840;1512;5600;520;16632;35000
Jardín;39900;950;1900;4750;560;21945;39000
Mercado;33600;800;1520;4000;500;18480;33000
```

Y después el mes anterior:

```text
Tienda;Ventas;Tickets;Unidades;Visitas;Horas;Coste;Objetivo
Puerto;52000;1300;2600;6500;620;28600;52000
Estación;36288;1008;1814;5600;580;19958,40;35000
Jardín;39480;940;1880;4700;560;21714;39000
Mercado;33180;790;1501;3950;500;18249;33000
```

En Test A/B, usa conversión actual `13,3`, mejora mínima `35` y las visitas y ventas del apartado 3. En Matriz de decisión, copia los pesos y las notas del apartado 4.

O pídeselo a Claude con la skill instalada: «Usa diagnostico-es-no-es: en Estación baja la conversión solo por las tardes», seguido de los datos y los cambios del día 1.

[Volver a los casos](README.md)
