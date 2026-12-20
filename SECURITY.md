# Política de seguridad

## Qué no contiene este repositorio

Este repositorio no debe contener nunca:

- Claves de API, tokens ni contraseñas
- Archivos `.env` ni configuración privada
- Direcciones IP, rutas personales del equipo ni datos personales
- Memoria o historial de agentes de IA

Esto vale también para lo que se escribe **fuera del código**: mensajes de commit, nombres de rama, títulos y descripciones de PR e issues, revisiones y comentarios, tanto de personas como de agentes de IA (Claude, GPT). Las reglas completas para los agentes están en [AGENTS.md](AGENTS.md).

Las claves se configuran siempre en local, en un archivo `.env` que está excluido por `.gitignore`.

## Comprobaciones automáticas

- **Antes de cada commit** (`.githooks/pre-commit`): bloquea el commit si detecta claves, contraseñas, IP o rutas personales.
- **En GitHub, en cada cambio** (`.github/workflows/secret-scan.yml`): analiza todo el historial con [Gitleaks](https://github.com/gitleaks/gitleaks) y busca IP, rutas y datos personales.
- **En el texto de PR, issues y comentarios** (`.github/workflows/revisar-texto.yml`): revisa títulos, descripciones, revisiones y comentarios con el mismo escáner. En GitHub solo muestra el campo y la línea, nunca el valor encontrado.
- **Revisión periódica**: la misma comprobación se repite automáticamente **cada lunes**, aunque no haya cambios.
- **Actualizaciones** (`.github/dependabot.yml`): Dependabot revisa cada semana si las herramientas usadas tienen parches de seguridad.
- **Protección de GitHub**: el escaneo de secretos y la protección al subir (*push protection*) están activados en el repositorio.

## Revisión manual

Para revisar todo el repositorio en cualquier momento:

```bash
bash .githooks/check-sensitive.sh --all
```

## Si se publica un secreto por error

1. **Darlo por comprometido** y revocarlo en el proveedor (Anthropic, OpenAI, GitHub…). Crear uno nuevo y guardarlo solo en el `.env` local.
2. Borrarlo del repositorio **no basta**: GitHub conserva el historial de commits y el de ediciones de los comentarios. Un comentario con un secreto se **borra** (no se edita) y la clave se revoca igualmente.
3. Para limpiar el historial de commits decide el propietario. Ningún agente reescribe historial ni borra comentarios por su cuenta.

## Informar de un problema

Si encuentras información sensible en este repositorio, abre un *issue* indicando solo el tipo y el lugar (archivo y línea), **sin copiar el dato sensible**.
