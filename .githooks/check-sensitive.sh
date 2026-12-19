#!/usr/bin/env bash
# Busca información sensible antes de que llegue a GitHub.
#   Sin argumentos: revisa solo los archivos preparados para el commit.
#   --all:          revisa todos los archivos del repositorio.
# Si encuentra algo, muestra dónde y termina con error (el commit se bloquea).

set -u

PATTERNS=(
  'sk-ant-[A-Za-z0-9_-]{10,}'                 # Claves de Anthropic
  'sk-(proj-)?[A-Za-z0-9_-]{20,}'             # Claves de OpenAI
  'gh[pousr]_[A-Za-z0-9]{20,}'                # Tokens de GitHub
  'github_pat_[A-Za-z0-9_]{20,}'              # Tokens de GitHub (nuevos)
  'AKIA[0-9A-Z]{16}'                          # Claves de AWS
  'AIza[0-9A-Za-z_-]{30,}'                    # Claves de Google
  'xox[abposr]-[A-Za-z0-9-]{10,}'             # Tokens de Slack
  '-----BEGIN [A-Z ]*PRIVATE KEY-----'        # Claves privadas
  '(api[_-]?key|apikey|secret|password|passwd|contrase(ñ|n)a|clave|token)[[:space:]]*[:=][[:space:]]*["'"'"'][^"'"'"']{8,}["'"'"']'   # Valor escrito entre comillas
  '^[[:space:]]*[A-Z0-9_]*(KEY|TOKEN|SECRET|PASSWORD|PASS)[A-Z0-9_]*[[:space:]]*=[[:space:]]*[^[:space:]]{8,}'                   # Estilo .env
  '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b'           # Direcciones IP
  '[A-Za-z]:[\\/]+Users[\\/]+[A-Za-z0-9._-]+'  # Rutas personales de Windows
  '/(Users|home)/[A-Za-z0-9._-]+/'            # Rutas personales de Mac/Linux
  '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'  # Correos electrónicos
)

# Valores que no son sensibles y se permiten
ALLOW='127\.0\.0\.1|0\.0\.0\.0|255\.255\.255\.|noreply@|users\.noreply\.github\.com|example\.(com|org)|@v[0-9]|tu-clave-aqui|your-key-here|sk-ant-api03-\.\.\.'

if [ "${1:-}" = "--all" ]; then
  FILES=$(git ls-files)
else
  FILES=$(git diff --cached --name-only --diff-filter=ACM)
fi

found=0
for f in $FILES; do
  case "$f" in
    .githooks/*) continue ;;   # Este propio script contiene los patrones
  esac
  [ -f "$f" ] || continue
  for p in "${PATTERNS[@]}"; do
    hits=$(grep -nIE -- "$p" "$f" 2>/dev/null | grep -vE "$ALLOW")
    if [ -n "$hits" ]; then
      echo "⚠️  Posible dato sensible en $f:"
      echo "$hits" | sed 's/^/    línea /' | cut -c1-120
      found=1
    fi
  done
  case "$f" in
    *.env|.env*|*.pem|*.key|*memoria*.json|*_ids.json)
      echo "⛔ Archivo prohibido: $f"; found=1 ;;
  esac
done

if [ "$found" -ne 0 ]; then
  echo ""
  echo "Bloqueado: revisa lo anterior antes de subirlo."
  exit 1
fi
echo "✅ Sin datos sensibles."
