# 🧩 Skills

[Casos de prueba y criterios de aceptación](evaluacion.md) · [Catálogo web](../index.html)

**🇬🇧** A selection of 38 Claude Skills for business work, written in Spanish. [Ten of them are also available in English](../skills-en/README.md). The author rated each skill from 1 to 10 for usefulness (how often it is needed, the impact of the result and how much better it is than Claude without the skill); only those scoring **7 or more** are published here, grouped by department and sorted by score.

**🇪🇸** Selección de 38 Claude Skills para el trabajo de empresa. El autor puntuó cada una del 1 al 10 en utilidad (frecuencia de uso, impacto del resultado y cuánto mejora a Claude sin la skill) y aquí solo están las que sacan **7 o más**, separadas por departamento y ordenadas por nota.

Las notas son valoraciones editoriales. Hay [5 de 38 skills medidas](evaluacion-resultados.md) frente al mismo modelo sin skill: el criterio mínimo se cumple en 15 de 15 respuestas con skill y en 12 de 15 sin ella. Toda la diferencia viene de una sola skill, `analista-viabilidad-comercializacion`, y con skill el modelo tarda más. Faltan por medir las otras 33. [Método de evaluación y caso de prueba](../docs/comprobaciones.md).

## Cómo instalarlas

- **Claude Code**: copia la carpeta de la skill (la que contiene `SKILL.md`) en `~/.claude/skills/` o en `.claude/skills/` de tu proyecto.
- **Claude.ai**: comprime la carpeta de la skill en un `.zip` y súbela en *Configuración → Capacidades → Skills*.

Algunas skills recomiendan una [herramienta](../herramientas/) que funciona en el navegador, sin conexión.

## Índice

| Departamento | Skills | Nota media |
|---|:-:|:-:|
| [Finanzas](#finanzas) | 4 | 8.2 |
| [Dirección y estrategia](#direccion) | 6 | 7.7 |
| [Comercial](#comercial) | 3 | 7.7 |
| [Marketing](#marketing) | 6 | 7.7 |
| [Pensamiento y decisión](#pensamiento-y-decision) | 7 | 7.6 |
| [Atención al cliente](#atencion-al-cliente) | 2 | 7.0 |
| [Operaciones](#operaciones) | 2 | 7.0 |
| [Recursos humanos](#recursos-humanos) | 2 | 7.0 |
| [Tecnología](#tecnologia) | 2 | 7.0 |
| [Creación de artifacts](#artifacts) | 2 | 7.0 |
| [Aprendizaje y skills](#aprendizaje-y-skills) | 2 | 7.0 |

<a id="finanzas"></a>

## Finanzas

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **9** | [`prevision-de-tesoreria`](finanzas/prevision-de-tesoreria/SKILL.md) | Modelo de 13 semanas con palancas ordenadas por coste y herramienta propia; responde a la pregunta que más importa (¿llego?). |
| **9** | [`precios-y-margenes`](finanzas/precios-y-margenes/SKILL.md) | Coste completo, cascada de precio y sensibilidad: impacto directo en beneficio. |
| **8** | [`gestion-de-cobros`](finanzas/gestion-de-cobros/SKILL.md) | Antigüedad de deuda, escalado por fases y mensajes listos; resultado en caja inmediato. |
| **7** | [`analisis-de-desviaciones`](finanzas/analisis-de-desviaciones/SKILL.md) | Puente precio-volumen-mezcla-coste bien resuelto; útil cada cierre de mes. |

<a id="direccion"></a>

## Dirección y estrategia

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **9** | [`analista-viabilidad-comercializacion`](direccion/analista-viabilidad-comercializacion/SKILL.md) | La más completa del repo: mercado, unit economics, finanzas, legal España/UE y plan de 90 días en un solo método. |
| **8** | [`memo-de-decision`](direccion/memo-de-decision/SKILL.md) | Convierte cualquier decisión en un documento aprobable; se usa a menudo y ahorra horas. |
| **8** | [`pronostico-calibrado`](direccion/pronostico-calibrado/SKILL.md) | Tasa base, rangos y actualización con evidencia: corrige el exceso de confianza, algo que Claude no hace solo. |
| **7** | [`plan-estrategico`](direccion/plan-estrategico/SKILL.md) | Estrategia en una página bajada a OKR; útil una o dos veces al año pero de alto impacto. |
| **7** | [`cuadro-de-mando`](direccion/cuadro-de-mando/SKILL.md) | Árbol de valor e indicadores con umbrales; evita el panel con 40 KPIs. |
| **7** | [`teoria-de-juegos`](direccion/teoria-de-juegos/SKILL.md) | Diferencial para precios, entradas en mercado y negociaciones a varias bandas. |

<a id="comercial"></a>

## Comercial

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **8** | [`lectura-de-poder`](comercial/lectura-de-poder/SKILL.md) | Muy diferencial: mapa de palancas y respuesta elegida en descuentos y negociaciones del día a día. |
| **8** | [`propuesta-comercial`](comercial/propuesta-comercial/SKILL.md) | Propuesta orientada a decisión con opciones de precio; se usa constantemente. |
| **7** | [`cualificacion-de-oportunidades`](comercial/cualificacion-de-oportunidades/SKILL.md) | MEDDICC aplicado con decisión de seguir o no; ahorra tiempo de ventas. |

<a id="marketing"></a>

## Marketing

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **8** | [`posicionamiento`](marketing/posicionamiento/SKILL.md) | Método en 6 componentes con jerarquía de mensajes; base de todo el marketing. |
| **8** | [`optimizacion-de-conversion`](marketing/optimizacion-de-conversion/SKILL.md) | Auditoría en 7 capas y experimentos priorizados, con calculadora A/B. |
| **8** | [`entrevistas-de-descubrimiento`](marketing/entrevistas-de-descubrimiento/SKILL.md) | Preguntas por hechos pasados, no intenciones: evita validar ideas con cumplidos. |
| **8** | [`traductor-de-cliente`](marketing/traductor-de-cliente/SKILL.md) | Reescribe textos con el lenguaje del cliente; petición muy frecuente y mejora visible. |
| **7** | [`rentabilidad-de-canales`](marketing/rentabilidad-de-canales/SKILL.md) | CAC, LTV y atribución con cautela; decide dónde mover el presupuesto. |
| **7** | [`nota-de-prensa-futura`](marketing/nota-de-prensa-futura/SKILL.md) | PR/FAQ que mata ideas flojas antes de construirlas. |

<a id="pensamiento-y-decision"></a>

## Pensamiento y decisión

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **8** | [`pre-mortem`](pensamiento-y-decision/pre-mortem/SKILL.md) | Rápida, aplicable a cualquier proyecto y encuentra riesgos que nadie dice en voz alta. |
| **8** | [`detector-de-supuestos`](pensamiento-y-decision/detector-de-supuestos/SKILL.md) | Lista lo que se da por hecho y diseña pruebas baratas; evita invertir a ciegas. |
| **8** | [`interrogatorio`](pensamiento-y-decision/interrogatorio/SKILL.md) | Preguntas por rondas con respuesta recomendada; mejora cualquier encargo antes de empezar. |
| **8** | [`investigacion-con-fuentes`](pensamiento-y-decision/investigacion-con-fuentes/SKILL.md) | Cada dato citado y verificado, hechos separados de opiniones. |
| **7** | [`abogado-del-diablo`](pensamiento-y-decision/abogado-del-diablo/SKILL.md) | Crítica desde cuatro bandos con golpes evaluados, no pegas sueltas. |
| **7** | [`consejo-asesor`](pensamiento-y-decision/consejo-asesor/SKILL.md) | Cinco perfiles con voto secreto y veredicto condicionado. |
| **7** | [`recortador`](pensamiento-y-decision/recortador/SKILL.md) | El 80/20 aplicado a planes desbordados; uso muy frecuente. |

<a id="atencion-al-cliente"></a>

## Atención al cliente

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **7** | [`gestion-de-reclamaciones`](atencion-al-cliente/gestion-de-reclamaciones/SKILL.md) | Respuesta lista, compensación proporcional y acción para que no se repita. |
| **7** | [`retencion-de-clientes`](atencion-al-cliente/retencion-de-clientes/SKILL.md) | Abandono, alertas tempranas y reactivación: retener cuesta menos que captar. |

<a id="operaciones"></a>

## Operaciones

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **7** | [`diagnostico-es-no-es`](operaciones/diagnostico-es-no-es/SKILL.md) | Kepner-Tregoe (es / no es) encuentra causas reales y además decide con criterios ponderados. |
| **7** | [`mejora-de-procesos`](operaciones/mejora-de-procesos/SKILL.md) | DMAIC y lean con causa raíz y plan medible. |

<a id="recursos-humanos"></a>

## Recursos humanos

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **7** | [`seleccion-por-competencias`](recursos-humanos/seleccion-por-competencias/SKILL.md) | Entrevista estructurada y rúbrica: contrataciones más justas y comparables. |
| **7** | [`gestion-del-desempeno`](recursos-humanos/gestion-del-desempeno/SKILL.md) | Guiones para conversaciones difíciles y plan de mejora; alta demanda. |

<a id="tecnologia"></a>

## Tecnología

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **7** | [`respuesta-a-incidentes`](tecnologia/respuesta-a-incidentes/SKILL.md) | Primeros 60 minutos y notificaciones obligatorias: crítica cuando hace falta. |
| **7** | [`automatizacion-de-procesos`](tecnologia/automatizacion-de-procesos/SKILL.md) | Inventario priorizado por retorno; muy demandada con la IA. |

<a id="artifacts"></a>

## Creación de artifacts

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **7** | [`revision-de-artifact`](artifacts/revision-de-artifact/SKILL.md) | Prueba real con navegador y rúbrica de 9 puntos; sube mucho la calidad final. |
| **7** | [`direccion-de-arte`](artifacts/direccion-de-arte/SKILL.md) | Evita el aspecto genérico de IA con concepto y variables CSS. |

<a id="aprendizaje-y-skills"></a>

## Aprendizaje y skills

| Nota | Skill | Por qué es útil |
|:-:|---|---|
| **7** | [`optimizador-de-skills`](aprendizaje-y-skills/optimizador-de-skills/SKILL.md) | Diagnóstico y mejora de cualquier SKILL.md, probada sobre sí misma. |
| **7** | [`profesor-particular`](aprendizaje-y-skills/profesor-particular/SKILL.md) | Curso por sesiones con práctica y repaso; sirve para cualquier tema. |

## Autoría y licencia

Skills de [NEOWORLD-maker](https://github.com/NEOWORLD-maker), con licencia [MIT](LICENSE). `interrogatorio` y `profesor-particular` son adaptaciones al español de [mattpocock/skills](https://github.com/mattpocock/skills) (MIT), como indica cada archivo.
