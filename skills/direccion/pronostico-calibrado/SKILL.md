---
name: "pronostico-calibrado"
description: "Úsala para estimar algo incierto con números honestos en vez de intuiciones: '¿qué probabilidad hay de que salga bien?', 'cuánto tardaremos de verdad', 'cuánto podemos vender', 'estímalo a ojo', 'tamaño de mercado rápido', '¿este dato cambia algo?'. Parte de la tasa base, da rangos, actualiza con cada evidencia y acota lo que no se puede medir con descomposición. No la uses si el dato se puede consultar o medir: búscalo."
metadata:
  author: "NEOWORLD-maker"
---

# Pronóstico calibrado

> Autoría: **NEOWORLD-maker** ([GitHub](https://github.com/NEOWORLD-maker))

Objetivo: sustituir "seguramente", "va a ir bien" y cifras redondas inventadas por estimaciones con rango, origen y la señal que las desmentiría. Un pronóstico calibrado acierta en su intervalo del 80 % unas 8 de cada 10 veces.

## Modos
- **Rápido**: afirmación + tasa base + rango 80 % + qué lo desmentiría.
- **Completo**: los 6 pasos con tabla de actualizaciones.

## 1. Afirmación comprobable
Resultado + plazo + unidad. Mal: "el lanzamiento irá bien". Bien: "≥ 400 clientes de pago a 30 de junio".

## 2. Tasa base primero (visión externa)
- ¿De qué grupo de casos parecidos es esto un ejemplo? (proyectos de software de este tamaño, lanzamientos del sector, contrataciones de este perfil).
- ¿Con qué frecuencia les fue como esperamos? Esa es la probabilidad de partida.
- Ajusta desde ahí solo con una razón escrita de por qué este caso es distinto, y nombra un caso alternativo con su propia tasa.
- Si no hay grupo de referencia real, dilo: es una **conjetura**, no un pronóstico calibrado.
Referencias útiles cuando no hay datos propios: los proyectos grandes se retrasan y desvían de coste con mucha más frecuencia de lo planeado; el optimismo del propio equipo es la norma, así que ensancha.

## 3. Rango, no punto
Da intervalos del 50 % y del 80 %. Supón exceso de confianza y ensancha si la visión externa es pobre. Nunca más precisión que la que permite el dato (nada de "37,4 %" sobre una conjetura).

## 4. Actualizar con evidencia
Cuando llega un dato nuevo, pregunta: ¿cuánto más probable es ver esto si la hipótesis es cierta que si es falsa?
- Probabilidades → posibilidades: p / (1 − p). Multiplica por esa razón. Vuelve: posibilidades / (1 + posibilidades).
- Fuerza orientativa de la razón: 1,5-3× débil · 3-10× moderada · 10-100× fuerte · >100× decisiva. Una razón cercana a 1 es ruido aunque sea llamativa.
- Ejemplo: base 20 % (posibilidades 0,25). Un piloto positivo es 4 veces más probable si el producto funciona → 0,25 × 4 = 1 → 50 %.
- En sucesos raros, una señal vistosa suele seguir dejando la mayoría de probabilidad en falsa alarma.

## 5. Acotar lo que no se puede medir (descomposición)
Cantidad = factor 1 × factor 2 × … Da rango a cada factor, multiplica y comunica "unas X, con margen de 3-5 veces". Pregunta: ¿cambiaría la decisión si me equivoco por 10? Si un factor se puede consultar, consúltalo.

## 6. Implicación para decidir
Qué harías si el valor real cae en el extremo bajo y qué si cae en el alto. Si la decisión es la misma en todo el rango, deja de estimar y actúa. Si no, nombra el dato más barato que estrecharía el rango.

## Formato de salida
1. **Afirmación**. 2. **Tasa base** y ajuste. 3. **Rango 50 % / 80 %**. 4. **Actualizaciones** (tabla: evidencia, razón, antes → después). 5. **Descomposición** si se usó. 6. **Implicación** y señal que lo desmentiría.

## Reglas
- Nunca vistas un dato consultable de probabilidad: búscalo.
- Nunca inventes tasas base ni fuentes; si es memoria aproximada, dilo.
- Separa siempre lo que se sabe de lo que se supone.

## Antes de entregar
- [ ] Hay tasa base o la etiqueta "conjetura".
- [ ] Hay rango y señal de refutación.
- [ ] Se dice si la decisión cambia dentro del rango.

## Conexiones
Alimenta a `memo-de-decision`, `prevision-de-ventas`, `analista-viabilidad-comercializacion` y `pre-mortem` con estimaciones honestas.

## Herramienta
Si el usuario quiere jugar con los números, recomiéndale la herramienta [Simulador de escenarios](../../../herramientas/simulador-de-escenarios/index.html) del repositorio: convierte los supuestos en rangos y da la probabilidad de ganar dinero y qué supuesto pesa más. Funciona en el navegador, sin conexión.
