#!/usr/bin/env bash
# Face câte un .tar pe limbaj din data/ (fișierele sunt deja .gz, deci tar fără recomprimare),
# plus SHA256SUMS. Rulează din repo-ul de date:
#   bash ../prng-benchmark/tools/make_release_tars.sh [DATA_DIR] [OUT_DIR]
# Implicit: DATA_DIR=data, OUT_DIR=release. Fiecare .tar trebuie să aibă sub 2 GB (limita GitHub Releases).
set -euo pipefail
DATA="${1:-data}"; OUT="${2:-release}"
[ -d "$DATA" ] || { echo "nu există $DATA (rulează din rng-benchmark-data)"; exit 1; }
mkdir -p "$OUT"
for d in "$DATA"/*/; do
  l=$(basename "$d"); t="$OUT/$l.tar"
  echo "-> $t"
  COPYFILE_DISABLE=1 tar -cf "$t" -C "$DATA" "$l"
  sz=$(wc -c < "$t")
  [ "$sz" -lt 2000000000 ] || echo "ATENȚIE: $t are $sz octeți (peste 2 GB); împarte-l pe metode"
done
( cd "$OUT" && shasum -a 256 *.tar > SHA256SUMS && cat SHA256SUMS )
ls -lh "$OUT"
