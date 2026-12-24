#!/usr/bin/env bash
# Busca información sensible antes de que llegue a GitHub.
#   Sin argumentos: revisa solo los archivos preparados para el commit.
#   --all:          revisa todos los archivos del repositorio.
#   --text F...:    revisa los archivos de texto indicados (por ejemplo, el
#                   título, la descripción o un comentario de una PR).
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
  '(sk|rk)_live_[A-Za-z0-9]{16,}'             # Claves de Stripe
  'hf_[A-Za-z0-9]{30,}'                       # Tokens de Hugging Face
  'ya29\.[A-Za-z0-9_-]{20,}'                  # Tokens OAuth de Google
  '[0-9]{8,10}:AA[A-Za-z0-9_-]{30,}'          # Tokens de bots de Telegram
  'eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}'   # Tokens JWT
  '-----BEGIN [A-Z ]*PRIVATE KEY-----'        # Claves privadas
  '(api[_-]?key|apikey|secret|password|passwd|contrase(ñ|n)a|clave|token)[[:space:]]*[:=][[:space:]]*["'"'"'][^"'"'"']{8,}["'"'"']'   # Valor escrito entre comillas
  '^[[:space:]]*[A-Z0-9_]*(KEY|TOKEN|SECRET|PASSWORD|PASS)[A-Z0-9_]*[[:space:]]*=[[:space:]]*[^[:space:]]{8,}'                   # Estilo .env
  '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b'           # Direcciones IP
  '[A-Za-z]:[\\/]+Users[\\/]+[A-Za-z0-9._-]+'  # Rutas personales de Windows
  '/(Users|home)/[A-Za-z0-9._-]+/'            # Rutas personales de Mac/Linux
  '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'  # Correos electrónicos
  # Teléfonos españoles: 9 cifras seguidas o en grupos 3-3-3, 3-2-2-2 y 2-3-2-2.
  # El final opcional abarca el correo sin respuesta de GitHub, que empieza por un número.
  '\b(0034[ .-]?)?([6-9][0-9]{8}|[6-9][0-9]{2}[ .-][0-9]{3}[ .-][0-9]{3}|[6-9][0-9]{2}([ .-][0-9]{2}){3}|[89][0-9][ .-][0-9]{3}([ .-][0-9]{2}){2})\b([+][A-Za-z0-9-]+@users\.noreply\.github\.com)?'
  '[+][1-9]([ .()-]{0,2}[0-9]){8,14}\b'   # Teléfonos con prefijo internacional
  '\b([0-9]{8}|[0-9]{2}\.[0-9]{3}\.[0-9]{3})([ -]?[A-HJ-NP-TV-Z]|-?[g-hj-np-tv-z])\b'   # DNI
  '\b[XYZxyz][ -]?[0-9]{7}[ -]?[A-Za-z]\b'      # NIE
  '\b([A-Z]{2}|es)[0-9]{2}([ -]?[A-Z0-9]{4}){3,7}([ -]?[A-Z0-9]{1,3})?\b'   # IBAN
)

# Valores que no son sensibles y se permiten. Se comparan con CADA coincidencia
# completa, nunca con la línea: un valor permitido no oculta lo que tenga al lado.
MARCADOR='(tu-clave-aqui|your-key-here|sk-ant-api03-\.\.\.)'
CIERRE='["'"'"'`,;.)]*'
ALLOW=(
  '127\.0\.0\.1'                                       # Este mismo equipo
  '0\.0\.0\.0'
  '255\.255\.255\.[0-9]{1,3}'                          # Máscaras de red
  'noreply@[A-Za-z0-9.-]+'                             # Correos que no reciben
  '[^@]+@users\.noreply\.github\.com'
  '[^@]+@([A-Za-z0-9-]+\.)*example\.(com|org)'         # Dominios de ejemplo
  '[^@]+@v[0-9]+(\.[0-9]+)+([.-][A-Za-z0-9.-]+)?'      # Versiones: paquete@v1.2.3-beta.rc
  '[+]20[0-9]{2}-[0-9]{2}-[0-9]{2}.*'                  # Fecha en una línea añadida de un diff
  '9{9}'                                               # Número de relleno
  '[6-9][0-9]{2}([ .]000){2}'                          # Cifras redondas en millones
  "[^:=]*[:=][[:space:]]*[\"']?${MARCADOR}${CIERRE}"   # Marcadores en lugar de la clave
)
# Une la lista en una sola expresión; «^número:» es el prefijo que añade grep -n.
ALLOW_RE="^[0-9]+:($(IFS='|'; echo "${ALLOW[*]}"))\$"

# Quita del principio de cada línea las asignaciones con marcador, para revisar
# también las que vayan detrás en la misma línea.
quitar_marcadores() {
  sed -E -e ':a' \
    -e "s/^[[:space:]]*[A-Z0-9_]+[[:space:]]*=[[:space:]]*[\"']?${MARCADOR}${CIERRE}([[:space:]]+|\$)//" \
    -e 'ta' -- "$1" || cat -- "$1"   # Si sed falla, se revisa el texto tal cual
}

SKIP_HOOKS=1
HIDE=0
[ "${CI:-}" = "true" ] && HIDE=1
if [ "${1:-}" = "--all" ]; then
  listar() { git ls-files -z; }
elif [ "${1:-}" = "--text" ]; then
  shift
  TEXTOS=("$@")
  listar() { [ "${#TEXTOS[@]}" -eq 0 ] || printf '%s\0' "${TEXTOS[@]}"; }
  SKIP_HOOKS=0
  HIDE=1
else
  listar() { git diff --cached --name-only --diff-filter=ACM -z; }
fi

found=0
# Los nombres llegan separados por un byte nulo: así se revisan también los
# archivos con espacios, tildes o eñes en el nombre.
while IFS= read -r -d '' f; do
  if [ "$SKIP_HOOKS" -eq 1 ]; then
    case "$f" in
      .githooks/*) continue ;;   # Este propio script contiene los patrones
    esac
  fi
  [ -f "$f" ] || continue
  nombre=${f//[[:cntrl:]]/?}   # Para mostrarlo sin saltos de línea ni códigos
  for p in "${PATTERNS[@]}"; do
    grep -qIE -- "$p" "$f" 2>/dev/null || continue
    # -o separa cada coincidencia para valorarla por su cuenta.
    hits=$(quitar_marcadores "$f" | grep -naoE -- "$p" | grep -avE "$ALLOW_RE")
    if [ -n "$hits" ]; then
      echo "⚠️  Posible dato sensible en $nombre:"
      if [ "$HIDE" -eq 1 ]; then
        # En GitHub los registros son públicos: se muestra la línea, no el valor.
        echo "$hits" | cut -d: -f1 | sort -nu | sed 's/^/    línea /'
      else
        echo "$hits" | sed 's/^/    línea /' | cut -c1-120
      fi
      found=1
    fi
  done
  case "$f" in
    *.env|.env*|*.pem|*.key|*memoria*.json|*_ids.json)
      echo "⛔ Archivo prohibido: $nombre"; found=1 ;;
  esac
done < <(listar)

if [ "$found" -ne 0 ]; then
  echo ""
  echo "Bloqueado: revisa lo anterior antes de subirlo."
  exit 1
fi
echo "✅ Sin datos sensibles."
