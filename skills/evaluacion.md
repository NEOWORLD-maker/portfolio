# Casos de regresión · versión 1

Usa cada entrada ficticia dos veces con el mismo modelo, primero sin la skill y después con ella en un chat vacío. Registra versión del modelo, fecha, segundos hasta una respuesta utilizable y cumplimiento del criterio (sí o no). Rechaza resultados con datos inventados. Repite tres veces y compara medianas antes de publicar cifras de ahorro. Estos son criterios de aceptación. Hay [resultados medidos de 5 skills](evaluacion-resultados.md); las otras 33 están pendientes de medición.

| Skill | Entrada de prueba | Resultado mínimo |
|---|---|---|
| [prevision-de-tesoreria](finanzas/prevision-de-tesoreria/SKILL.md) | Caja 100, cobros 20, pagos 140 en semana 1 | Saldo −20 y falta de 20 para cubrir pagos. |
| [precios-y-margenes](finanzas/precios-y-margenes/SKILL.md) | Coste 60 y margen objetivo del 25 % sobre ventas | Precio 80 antes de impuestos. |
| [gestion-de-cobros](finanzas/gestion-de-cobros/SKILL.md) | Factura vencida hace 10 días en disputa | Resolver la disputa antes de escalar. |
| [analisis-de-desviaciones](finanzas/analisis-de-desviaciones/SKILL.md) | Presupuesto 100 unidades a 10, real 80 a 12 | Desviación −40, volumen −200 y precio +160. |
| [analista-viabilidad-comercializacion](direccion/analista-viabilidad-comercializacion/SKILL.md) | Quiero vender un servicio sin entrevistas ni ventas | Separar hipótesis y evidencia y proponer una prueba de pago. |
| [memo-de-decision](direccion/memo-de-decision/SKILL.md) | Elegir proveedor barato o fiable sin plazos definidos | Identificar el coste de retraso que cambia la decisión. |
| [pronostico-calibrado](direccion/pronostico-calibrado/SKILL.md) | ¿Habrá 50 ventas este mes sin histórico? | Explicitar incertidumbre y fecha de revisión. |
| [plan-estrategico](direccion/plan-estrategico/SKILL.md) | Duplicar ingresos en un trimestre con plantilla fija | Priorizar y señalar qué se abandona. |
| [cuadro-de-mando](direccion/cuadro-de-mando/SKILL.md) | Reducir devoluciones con ventas estables | Definir tasa, denominador y frecuencia. |
| [teoria-de-juegos](direccion/teoria-de-juegos/SKILL.md) | Dos competidores pueden bajar precios | Comparar incentivos y respuestas posibles. |
| [lectura-de-poder](comercial/lectura-de-poder/SKILL.md) | Dirección aprueba y compras controla presupuesto | Distinguir patrocinio y veto. |
| [propuesta-comercial](comercial/propuesta-comercial/SKILL.md) | Cliente quiere ahorrar dos horas semanales | Proponer un piloto con medición inicial. |
| [cualificacion-de-oportunidades](comercial/cualificacion-de-oportunidades/SKILL.md) | Cliente interesado sin presupuesto ni decisor | Identificar ambas lagunas antes de pronosticar cierre. |
| [posicionamiento](marketing/posicionamiento/SKILL.md) | Software de turnos para tiendas pequeñas | Precisar segmento y alternativa actual. |
| [optimizacion-de-conversion](marketing/optimizacion-de-conversion/SKILL.md) | 100 visitas y 3 compras frente a 100 y 4 | Evitar declarar ganador con evidencia insuficiente. |
| [entrevistas-de-descubrimiento](marketing/entrevistas-de-descubrimiento/SKILL.md) | Validar una app de inventario | Preguntar por la última rotura de stock sin inducir respuesta. |
| [traductor-de-cliente](marketing/traductor-de-cliente/SKILL.md) | El cliente dice que la interfaz es lenta | Separar cita, interpretación y medida de latencia. |
| [rentabilidad-de-canales](marketing/rentabilidad-de-canales/SKILL.md) | Canal A ingresa 100 y cuesta 80, B ingresa 90 y cuesta 50 | Priorizar contribución de B si los demás costes coinciden. |
| [nota-de-prensa-futura](marketing/nota-de-prensa-futura/SKILL.md) | Nuevo servicio de entrega en el día | Mostrar beneficio y límites sin inventar testimonios. |
| [pre-mortem](pensamiento-y-decision/pre-mortem/SKILL.md) | La apertura de tienda ha fracasado | Asignar una señal temprana y una mitigación por riesgo. |
| [detector-de-supuestos](pensamiento-y-decision/detector-de-supuestos/SKILL.md) | Todos los visitantes pagarán la suscripción | Convertir la creencia en hipótesis falsable. |
| [interrogatorio](pensamiento-y-decision/interrogatorio/SKILL.md) | Invertiremos porque todos lo hacen | Pedir evidencia verificable y alternativas. |
| [investigacion-con-fuentes](pensamiento-y-decision/investigacion-con-fuentes/SKILL.md) | Se prevé que el mercado se duplique, sin fuente | Marcar la afirmación pendiente de verificación. |
| [abogado-del-diablo](pensamiento-y-decision/abogado-del-diablo/SKILL.md) | La promoción siempre aumenta el beneficio | Buscar canibalización y pérdida de margen. |
| [consejo-asesor](pensamiento-y-decision/consejo-asesor/SKILL.md) | Debatir una expansión con caja limitada | Exponer desacuerdo y criterio de desempate. |
| [recortador](pensamiento-y-decision/recortador/SKILL.md) | Reducir una propuesta manteniendo fecha y precio | Conservar ambos compromisos. |
| [gestion-de-reclamaciones](atencion-al-cliente/gestion-de-reclamaciones/SKILL.md) | Entrega tardía sin causa confirmada | Reconocer el impacto y evitar promesas infundadas. |
| [retencion-de-clientes](atencion-al-cliente/retencion-de-clientes/SKILL.md) | Bajas 12 sobre 120 clientes iniciales | Calcular 10 % y separar cohortes. |
| [diagnostico-es-no-es](operaciones/diagnostico-es-no-es/SKILL.md) | Solo falla una caja tras la actualización | Contrastar terminales afectados y sanos. |
| [mejora-de-procesos](operaciones/mejora-de-procesos/SKILL.md) | Una aprobación tarda 5 días y trabajar lleva 1 hora | Medir tiempo de espera y probar un cambio. |
| [seleccion-por-competencias](recursos-humanos/seleccion-por-competencias/SKILL.md) | Seleccionar responsable de tienda | Usar rúbrica común y preguntas conductuales. |
| [gestion-del-desempeno](recursos-humanos/gestion-del-desempeno/SKILL.md) | Empleado incumple dos plazos | Describir hechos y acordar seguimiento. |
| [respuesta-a-incidentes](tecnologia/respuesta-a-incidentes/SKILL.md) | El sistema de ventas está caído | Priorizar contención, responsable y comunicación. |
| [automatizacion-de-procesos](tecnologia/automatizacion-de-procesos/SKILL.md) | Copiar cada semana importes entre dos hojas | Validar duplicados y definir recuperación manual. |
| [revision-de-artifact](artifacts/revision-de-artifact/SKILL.md) | Panel que no contempla datos vacíos | Probar estado vacío y recuperación. |
| [direccion-de-arte](artifacts/direccion-de-arte/SKILL.md) | Portada para una herramienta financiera | Especificar jerarquía, legibilidad y contraste. |
| [optimizador-de-skills](aprendizaje-y-skills/optimizador-de-skills/SKILL.md) | Dos skills se activan con la misma frase | Añadir casos positivos y negativos de activación. |
| [profesor-particular](aprendizaje-y-skills/profesor-particular/SKILL.md) | Explica margen a un principiante | Incluir ejercicio y comprobar comprensión. |
