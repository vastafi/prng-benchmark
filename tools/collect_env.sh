#!/usr/bin/env bash
# Colectează versiunile uneltelor folosite, în DEST/<limbaj>.txt (implicit ./environment, in proiect).
# Folosire: tools/collect_env.sh [DEST]
DEST="${1:-environment}"
mkdir -p "$DEST"
w() { # w limbaj comanda...
  local l="$1"; shift
  { echo "# $l  ($(date -u +%Y-%m-%dT%H:%MZ))"
    echo "os: $(uname -srm)"; echo "cpu: $(sysctl -n machdep.cpu.brand_string 2>/dev/null || grep -m1 'model name' /proc/cpuinfo 2>/dev/null)"
    for c in "$@"; do echo "\$ $c"; bash -c "$c" 2>&1 | head -4; done; } > "$DEST/$l.txt"
  echo "scris $DEST/$l.txt"
}
w c        "cc --version"
w cpp      "c++ --version"
w csharp   "dotnet --version"
w fsharp   "dotnet --version" "dotnet fsi --version"
w go       "go version"
w java     "java -version" "javac -version"
w javascript "node --version"
w julia    "julia --version"
w mathematica "wolframscript -version" "mathematica -version"
w octave   "octave --version"
w perl     "perl -v"
w php      "php --version"
w pi       "python3 --version" "python3 -c 'import mpmath;print(mpmath.__version__)'"
w python   "python3 --version" "python3 -c 'import numpy;print(\"numpy\",numpy.__version__)'" "python3 -c 'import random;print(\"stdlib random\")'"
w r        "R --version"
w ruby     "ruby --version"
w rust     "rustc --version" "cargo --version"
w excel    "mdls -name kMDItemVersion /Applications/Microsoft\ Excel.app"
w matlab   "matlab -batch 'disp(version)'"
