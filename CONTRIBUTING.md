# Cómo contribuir

Este repositorio es **público** y en él trabajan el propietario (**NEOWORLD-maker**) y dos asistentes de IA: **Claude** y **GPT**. Las reglas completas para los agentes están en [AGENTS.md](AGENTS.md); este archivo resume el flujo para cualquier persona o agente.

## Flujo de trabajo

1. **Rama nueva** desde `main`, una por tarea. Nada se sube directo a `main` (hay una regla de rama que lo impide).
2. **Commits** pequeños y descriptivos, en español. El *pre-commit* revisa cada commit; actívalo una vez con:
   ```bash
   git config core.hooksPath .githooks
   ```
3. **PR hacia `main`** con la plantilla rellena, incluida la lista de seguridad.
4. **Comprobaciones automáticas**: Gitleaks, búsqueda de datos personales y revisión del texto de la PR y sus comentarios. Todas en verde.
5. **Revisión**: Claude y GPT pueden revisar con el formato de [AGENTS.md](AGENTS.md#4-formato-de-revisión). Sus comentarios son sugerencias.
6. **Decisión**: solo el propietario aprueba y fusiona.

## Quién hace qué

| Acción | Propietario | Claude / GPT | Otras personas |
|---|---|---|---|
| Abrir rama y PR | ✅ | ✅ si el propietario lo pide | ✅ desde un *fork* |
| Revisar y comentar | ✅ | ✅ con el formato de revisión | ✅ |
| Aplicar cambios en una rama | ✅ | Solo en su propia rama | Solo en su *fork* |
| Aprobar, fusionar, cerrar PR | ✅ | ❌ nunca | ❌ |
| Cambiar reglas, seguridad o `.github/` | ✅ | ❌ salvo petición expresa | ❌ |

## Seguridad: lo que nunca se publica

Claves, tokens, contraseñas, archivos `.env`, datos personales (correos, teléfonos, direcciones, nombres de clientes), rutas locales, IP y memoria o historial de agentes de IA. Esto vale para el código **y también** para mensajes de commit, títulos y textos de PR, revisiones y comentarios.

Si ves un secreto publicado, **no lo copies** al avisar: indica solo el tipo y el lugar. Detalles en [SECURITY.md](SECURITY.md).
