#!/usr/bin/env bash
# Corre el grabber de iptv-org para los sitios que aportan a WiiTV,
# con listas reducidas (canales/<sitio>.channels.xml). Registra por sitio
# en logs/ y un resumen incremental en logs/resumen.txt. Un sitio que
# falla o bloquea se registra y se sigue con los demás.
set -u
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GRABBER="${GRABBER:-/tmp/epg-grabber}"
mkdir -p "$BASE/guias-grabber" "$BASE/logs"
: > "$BASE/logs/resumen.txt"

# sitio:maxConnections
SITIOS=(
  "i.mjh.nz:5" "gatotv.com:2" "mi.tv:2" "plex.tv:3" "xumo.tv:3"
  "pluto.tv:3" "meuguia.tv:2" "movistarplus.es:2"
  "programacion-tv.elpais.com:2" "reportv.com.ar:2" "tv.blue.ch:2"
  "tv.sfr.fr:2" "cgates.lt:2" "tvpassport.com:2" "freeview.co.uk:2"
  "meo.pt:2" "programacion.tcc.com.uy:2" "nuevosiglo.com.uy:2"
  "cableplus.com.uy:2" "teleboy.ch:2"
)

cd "$GRABBER" || exit 1
for entrada in "${SITIOS[@]}"; do
  sitio="${entrada%%:*}"; conn="${entrada##*:}"
  canales="$BASE/canales/$sitio.channels.xml"
  salida="$BASE/guias-grabber/$sitio.xml"
  log="$BASE/logs/$sitio.log"
  [ -f "$canales" ] || { echo "$sitio SIN-LISTA" >> "$BASE/logs/resumen.txt"; continue; }
  inicio=$(date +%s)
  timeout 420 npm run grab --- --channels="$canales" --output="$salida" \
    --days=3 --maxConnections="$conn" > "$log" 2>&1
  codigo=$?
  dur=$(( $(date +%s) - inicio ))
  progs=0; chans=0
  if [ -f "$salida" ]; then
    progs=$(grep -c '<programme' "$salida" || true)
    chans=$(python3 -c "import re,sys; print(len(set(re.findall(r'<programme[^>]*channel=\"([^\"]+)\"', open(sys.argv[1],encoding='utf-8',errors='ignore').read()))))" "$salida")
  fi
  echo "$sitio exit=$codigo dur=${dur}s canales_con_programas=$chans programas=$progs" \
    >> "$BASE/logs/resumen.txt"
  echo "$sitio exit=$codigo dur=${dur}s canales=$chans programas=$progs"
done
echo "FIN" >> "$BASE/logs/resumen.txt"
