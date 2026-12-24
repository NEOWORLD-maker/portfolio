#!/usr/bin/env bash
# Pruebas de check-sensitive.sh. Uso: bash .githooks/probar-escaner.sh
# Todos los valores son inventados y se montan por piezas al ejecutar, para que
# este archivo no contenga nada con forma de clave, IP, correo o ruta personal.

set -u
ESCANER="$(cd "$(dirname "$0")" && pwd)/check-sensitive.sh"
TMP=$(mktemp -d) || exit 1
trap 'rm -rf "$TMP"' EXIT
total=0
fallos=0

# probar <0 = pasa | 1 = avisa> <descripción> <texto>
probar() {
  local salida codigo
  printf '%s\n' "$3" > "$TMP/texto"
  salida=$(cd "$TMP" && bash "$ESCANER" --text texto 2>&1)
  codigo=$?
  total=$((total + 1))
  if [ "$codigo" -ne "$1" ]; then
    echo "❌ $2 (esperado $1, obtenido $codigo)"
    fallos=$((fallos + 1))
  elif [ "$1" -eq 1 ] && ! grep -q 'línea 1$' <<< "$salida"; then
    echo "❌ $2 (no indica la línea)"
    fallos=$((fallos + 1))
  fi
}

X='XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX'
A='@'
IP="203.0.113"".7"                    # Rango reservado para documentación
CORREO="persona${A}empresa.test"
LOCAL="127.0.0"".1"
EJEMPLO="alguien${A}example.com"
MARCA='tu-clave-aqui'

# Un caso por cada patrón del escáner, en el mismo orden.
SENSIBLES=(
  "sk-""ant-$X"
  "sk-""proj-$X"
  "gh""p_$X"
  "github_""pat_$X"
  "AK""IA${X:0:16}"
  "AI""za$X"
  "xo""xb-$X"
  "sk_""live_$X"
  "h""f_$X"
  "ya""29.$X"
  "12345678"":AA$X"
  "ey""J$X.ey""J$X.$X"
  "-----BEGIN ""PRIVATE KEY-----"
  "pass""word = \"$X\""
  "SERVICIO_""TOKEN=$X"
  "$IP"
  "C:""\\Users\\persona"
  "/ho""me/persona/"
  "$CORREO"
)

for s in "${SENSIBLES[@]}"; do
  n=$((${n:-0} + 1))
  probar 1 "patrón $n solo" "$s"
  # El fallo corregido: un valor permitido al lado ocultaba el sensible.
  for permitido in "$LOCAL" "$EJEMPLO" "$MARCA" "noreply${A}example.org" "accion${A}v4"; do
    probar 1 "patrón $n seguido de un valor permitido" "$s $permitido"
    # El estilo .env solo se busca al principio de la línea.
    [ "$n" -eq 15 ] || probar 1 "patrón $n detrás de un valor permitido" "$permitido $s"
  done
done

# Un valor permitido dentro de otro sensible no lo convierte en permitido.
probar 1 "clave que contiene un marcador"      "SERVICIO_""TOKEN=$MARCA$X"
probar 1 "contraseña que contiene un dominio"  "pass""word = \"example.com-$X\""
probar 1 "dominio que empieza como el ejemplo" "persona${A}example.com.empresa.test"
probar 1 "dominio que acaba como el ejemplo"   "persona${A}miexample.com"
probar 1 "IP que contiene ceros"               "10.0"".0.0"
probar 1 "dominio que empieza por v y número"  "persona${A}v2.test"
probar 1 "segunda clave tras un marcador"      "UNA_""KEY=$MARCA OTRA_""KEY=$X"
probar 1 "segunda contraseña tras un marcador" "api_""key=\"$MARCA\", pass""word=\"$X\""
probar 1 "línea con fin de Windows"            "$LOCAL $CORREO"$'\r'

# Lo que ya se permitía y debe seguir pasando.
probar 0 "este equipo"            "http://$LOCAL:8000 y 0.0.0"".0"
probar 0 "máscara de red"         "255.255.255"".0"
probar 0 "correos de ejemplo"     "$EJEMPLO, otra${A}correo.example.org"
probar 0 "correos sin respuesta"  "noreply${A}empresa.test 1+a${A}users.noreply.github.com"
probar 0 "versiones"              "accion${A}v4 paquete${A}v1.2.3-beta.rc"
probar 0 "marcador en .env"       "SERVICIO_""KEY=$MARCA"
probar 0 "marcador con comillas"  "SERVICIO_""KEY=\"your-key-here\""
probar 0 "marcador con comentario" "SERVICIO_""KEY=$MARCA  # cámbiala"
probar 0 "marcador en código"     "api_""key: 'sk-ant-api03-...',"
probar 0 "marcador y Windows"     "SERVICIO_""KEY=$MARCA"$'\r'
probar 0 "varios marcadores"      "UNA_""KEY=$MARCA OTRA_""KEY=$MARCA python app.py"
probar 0 "texto normal"           "Una frase sin nada especial."

# Nombres de archivo especiales, en los tres modos y en un repositorio temporal.
probar_nombre() {
  local modo codigo repo="$TMP/repo"
  rm -rf "$repo"
  mkdir -p "$repo/carpeta" && git -C "$repo" init -q || exit 1
  printf '%s\n' "$3" > "$repo/$2"
  git -C "$repo" add -f -- "$2"
  for modo in --all "" --text; do
    case "$modo" in
      --all)  (cd "$repo" && bash "$ESCANER" --all) ;;
      --text) (cd "$repo" && bash "$ESCANER" --text "$2") ;;
      *)      (cd "$repo" && bash "$ESCANER") ;;
    esac > /dev/null 2>&1
    codigo=$?
    total=$((total + 1))
    if [ "$codigo" -ne "$1" ]; then
      echo "❌ archivo «$2» en modo ${modo:-commit} (esperado $1, obtenido $codigo)"
      fallos=$((fallos + 1))
    fi
  done
}

for archivo in "normal.txt" "con espacio.txt" "año y café.txt" "carpeta/dos  espacios.txt" "-guion.txt" "corchete[1]*.txt"; do
  # Windows no admite asteriscos en los nombres.
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) archivo=${archivo//\*/} ;; esac
  probar_nombre 1 "$archivo" "$CORREO"
  probar_nombre 0 "$archivo" "Una frase sin nada especial."
done
probar_nombre 1 "mi copia.env" "Una frase sin nada especial."

if [ "$fallos" -ne 0 ]; then
  echo "$fallos de $total pruebas han fallado."
  exit 1
fi
echo "✅ $total pruebas superadas."
