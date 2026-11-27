#!/usr/bin/env python3
"""Convertește fișiere rep_XX.txt (cifre lipite) în CSV, fără să schimbe originalele.

Folosire:
  python3 tools/to_csv.py out/python/random_randint/rep_01.txt                 # matrice 2000 x 2000 (implicit)
  python3 tools/to_csv.py out/python/random_randint/rep_01.txt --layout column  # o coloană, 4.000.000 rânduri
  python3 tools/to_csv.py out/python/random_randint/rep_01.txt --layout row     # un singur rând, 4.000.000 coloane
  python3 tools/to_csv.py out/python/random_randint --all                       # toate cele 50 dintr-un folder
  python3 tools/to_csv.py out/python/random_randint/rep_01.txt --out rep_01.csv --sep ";"

Excel: limită 1.048.576 rânduri și 16.384 coloane. Matricea 2000 x 2000 încape și se deschide direct;
'column' (4.000.000 rânduri) și 'row' (4.000.000 coloane) NU încap în Excel, sunt pentru R/Python/Julia.
Ordinea în matrice: pe rânduri (primele 2000 de cifre = primul rând).
"""
import argparse
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("path", help="fișier rep_XX.txt sau folder (cu --all)")
ap.add_argument("--layout", choices=["matrix", "column", "row"], default="matrix")
ap.add_argument("--side", type=int, default=2000, help="latura matricei (implicit 2000, adică 2000x2000)")
ap.add_argument("--sep", default=",")
ap.add_argument("--out", help="fișier CSV de ieșire (implicit lângă original, cu .csv)")
ap.add_argument("--all", action="store_true", help="convertește toate fișierele rep_*.txt din folder")
a = ap.parse_args()


def convert(src: Path, dst: Path):
    s = src.read_text().strip()
    if not s.isdigit():
        raise SystemExit(f"{src}: conține alte caractere decât cifre")
    sep = a.sep
    with open(dst, "w", newline="") as f:
        if a.layout == "matrix":
            if len(s) != a.side * a.side:
                raise SystemExit(f"{src}: {len(s)} cifre, dar matricea {a.side}x{a.side} are {a.side * a.side}")
            for i in range(0, len(s), a.side):
                f.write(sep.join(s[i:i + a.side]) + "\n")
        elif a.layout == "column":
            f.write("\n".join(s) + "\n")
        else:
            f.write(sep.join(s) + "\n")
    print(f"{src} -> {dst}")


p = Path(a.path)
if a.all:
    for f in sorted(p.glob("rep_*.txt")):
        convert(f, f.with_suffix(".csv"))
else:
    convert(p, Path(a.out) if a.out else p.with_suffix(".csv"))
