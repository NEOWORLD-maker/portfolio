# Política de seguridad

## Qué no contiene este repositorio

Este repositorio no debe contener nunca:

- Claves de API, tokens ni contraseñas
- Archivos `.env` ni configuración privada
- Direcciones IP, rutas personales del equipo ni datos personales
- Memoria o historial de agentes de IA

Las claves se configuran siempre en local, en un archivo `.env` que está excluido por `.gitignore`.

## Comprobaciones automáticas

- **Antes de cada commit** (`.githooks/pre-commit`): bloquea el commit si detecta claves, contraseñas, IP o rutas personales.
- **En GitHub, en cada cambio** (`.github/workflows/secret-scan.yml`): analiza todo el historial con [Gitleaks](https://github.com/gitleaks/gitleaks) y busca IP, rutas y datos personales.
- **Revisión periódica**: la misma comprobación se repite automáticamente **cada lunes**, aunque no haya cambios.
- **Actualizaciones** (`.github/dependabot.yml`): Dependabot revisa cada semana si las herramientas usadas tienen parches de seguridad.
- **Protección de GitHub**: el escaneo de secretos y la protección al subir (*push protection*) están activados en el repositorio.

## Revisión manual

Para revisar todo el repositorio en cualquier momento:

```bash
bash .githooks/check-sensitive.sh --all
```

## Informar de un problema

Si encuentras información sensible en este repositorio, abre un *issue* sin copiar el dato sensible en él.
