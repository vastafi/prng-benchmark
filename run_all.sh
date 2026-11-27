#!/usr/bin/env bash
# Folosire: ./run_all.sh [limbaj ...]   (implicit: toate cele disponibile)
# Env: N (4000000), REPS (50), OUT (./out)
# Limbaje: python r c cpp csharp fsharp java javascript go rust julia octave octave mathematica php perl ruby
set -u
ROOT="$(cd "$(dirname "$0")" && pwd)"
export OUT="${OUT:-$ROOT/out}" N="${N:-4000000}" REPS="${REPS:-50}"
mkdir -p "$OUT" "$ROOT/build"
OK=(); SKIP=(); FAIL=()

need() { command -v "$1" >/dev/null 2>&1; }
run() { # run <lang> <cmd-needed> <comando...>
  local lang="$1" tool="$2"; shift 2
  if ! need "$tool"; then SKIP+=("$lang ($tool lipsește)"); return; fi
  echo "=== $lang ==="
  if "$@"; then OK+=("$lang"); else FAIL+=("$lang"); fi
}

l_python()     { python3 "$ROOT/python/gen.py"; }
l_r()          { Rscript "$ROOT/r/gen.R"; }
l_c()          { gcc -O2 -o "$ROOT/build/c_gen" "$ROOT/c/gen.c" && "$ROOT/build/c_gen"; }
l_cpp()        { g++ -O2 -std=c++17 -o "$ROOT/build/cpp_gen" "$ROOT/cpp/gen.cpp" && "$ROOT/build/cpp_gen"; }
l_csharp()     { dotnet run -c Release --project "$ROOT/csharp"; }
l_fsharp()     { dotnet run -c Release --project "$ROOT/fsharp"; }
l_java()       { java "$ROOT/java/Gen.java"; }
l_javascript() { node "$ROOT/javascript/gen.js"; }
l_go()         { (cd "$ROOT/go" && go run .); }
l_rust()       { cargo run --release --manifest-path "$ROOT/rust/Cargo.toml"; }
l_julia()      { julia -O3 "$ROOT/julia/gen.jl"; }
l_matlab()     { matlab -batch "run('$ROOT/matlab/gen.m')"; }
l_octave()     { octave --no-gui "$ROOT/octave/gen.m"; }
l_mathematica() { wolframscript -file "$ROOT/mathematica/gen.wl"; }
l_php()        { php "$ROOT/php/gen.php"; }
l_perl()       { perl "$ROOT/perl/gen.pl"; }
l_ruby()       { ruby "$ROOT/ruby/gen.rb"; }

tool_for() {
  case "$1" in
    python) echo python3;; r) echo Rscript;; c) echo gcc;; cpp) echo g++;;
    csharp|fsharp) echo dotnet;; java) echo java;; javascript) echo node;;
    go) echo go;; rust) echo cargo;; julia) echo julia;; octave) echo octave;; octave) echo octave;; mathematica) echo wolframscript;; php) echo php;; perl) echo perl;; ruby) echo ruby;;
    *) echo "";;
  esac
}
langs=("$@"); [ ${#langs[@]} -eq 0 ] && langs=(python r c cpp csharp fsharp java javascript go rust julia octave octave mathematica php perl ruby)
for l in "${langs[@]}"; do
  t="$(tool_for "$l")"
  if [ -z "$t" ]; then echo "Limbaj necunoscut: $l"; continue; fi
  run "$l" "$t" "l_$l"
done

echo; echo "OK:   ${OK[*]-}"; echo "SKIP: ${SKIP[*]-}"; echo "FAIL: ${FAIL[*]-}"
echo "Excel: vezi excel/README.md (se rulează manual în Excel)."
python3 "$ROOT/tools/validate.py" "$OUT" --n "$N" --reps "$REPS" --csv "$OUT/validation_report.csv" >/dev/null && echo "Validare: OK" || echo "Validare: erori, vezi $OUT/validation_report.csv"
