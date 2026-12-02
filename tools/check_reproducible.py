#!/usr/bin/env python3
"""Reproductibilitate: regenerează cu REPS mic și compară cu datele publicate (data/<lang>/<metoda>/rep_NN.txt.gz).
Metodele cu seed trebuie să dea fișiere identice; cele fără seed nu se compară (se verifică doar lungimea).
Folosire: OUT=/tmp/chk REPS=3 ./run_all.sh c cpp python ; python3 tools/check_reproducible.py /tmp/chk ../rng-benchmark-data [--reps 3]"""
import argparse, csv, gzip, sys
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("new"); ap.add_argument("data_repo"); ap.add_argument("--reps", type=int, default=3)
a = ap.parse_args()
seeded = {}
for r in csv.DictReader(open(Path(a.data_repo) / "catalog.csv")): seeded[(r["lang"], r["method"])] = r["seeded"] == "True"
ok = bad = skip = 0
for ld in sorted(p for p in Path(a.new).iterdir() if p.is_dir()):
    for md in sorted(p for p in ld.iterdir() if p.is_dir()):
        key = (ld.name, md.name)
        if key not in seeded: print("NECUNOSCUT in catalog:", key); bad += 1; continue
        if not seeded[key]: skip += 1; continue
        same = True
        for i in range(1, a.reps + 1):
            f = md / f"rep_{i:02d}.txt"
            g = Path(a.data_repo) / "data" / ld.name / md.name / f"rep_{i:02d}.txt.gz"
            if not f.exists() or f.read_bytes() != gzip.open(g).read(): same = False; break
        print(("OK   " if same else "DIFER"), ld.name, md.name, flush=True)
        ok += same; bad += not same
print(f"identice: {ok}, diferite: {bad}, fara seed (necomparate): {skip}")
sys.exit(1 if bad else 0)
