#!/usr/bin/env bash
# Împachetează limbaj cu limbaj; opțional șterge originalul necomprimat DUPĂ ce copia e verificată.
# Folosire:
#   tools/pack_langs.sh out ../rng-benchmark-data c cpp                           # doar împachetează
#   tools/pack_langs.sh out ../rng-benchmark-data --delete-after-verify c cpp     # împachetează, verifică, apoi șterge out/c și out/cpp
# pack_data.py verifică fiecare fișier (decomprimă și compară cu originalul); la orice eroare se oprește fără să șteargă nimic.
set -u
if [ $# -lt 3 ]; then sed -n '2,6p' "$0"; exit 1; fi
OUT="$1"; DEST="$2"; shift 2
DEL=0
if [ "${1:-}" = "--delete-after-verify" ]; then DEL=1; shift; fi
HERE="$(cd "$(dirname "$0")" && pwd)"
for L in "$@"; do
  echo "=== $L ==="
  if [ ! -d "$OUT/$L" ]; then echo "Nu exista $OUT/$L (poate l-ai sters deja); sar peste"; continue; fi
  if ! python3 "$HERE/pack_data.py" "$OUT" "$DEST" "$L"; then
    echo "EROARE la $L: nu am sters nimic."; exit 1
  fi
  if [ "$DEL" -eq 1 ]; then
    rm -rf "$OUT/$L" && echo "Sters $OUT/$L (copia comprimata a fost verificata)."
  fi
  df -h "$DEST" | tail -1
done
echo "Gata."
