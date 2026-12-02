#!/usr/bin/env python3
"""Validează ieșirea: out/<limbaj>/<metoda>/rep_01..rep_REPS.txt, fiecare cu exact N caractere 0-9, chi-pătrat pe frecvențe, repetări identice.
Folosire: python3 tools/validate.py out [--n 4000000] [--reps 50] [--csv report.csv]
Cod de ieșire 1 dacă există erori structurale."""
import argparse, csv, sys
from pathlib import Path

CHI2_P01, CHI2_P001 = 21.666, 27.877  # df=9

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("--n", type=int, default=4_000_000)
ap.add_argument("--reps", type=int, default=50); ap.add_argument("--csv")
ap.add_argument("--pi-n", type=int, default=4_000_000, help="lungimea așteptată pentru folderul pi")
a = ap.parse_args()

rows, bad = [], 0
for ld in sorted(p for p in Path(a.root).iterdir() if p.is_dir()):
    nn = a.pi_n if ld.name == "pi" else a.n
    for md in sorted(p for p in ld.iterdir() if p.is_dir()):
        errs, chis = [], []
        files = sorted(md.glob("rep_*.txt"), key=lambda f: int(f.stem.split("_")[1]))
        if [f.name for f in files] != [f"rep_{i:02d}.txt" for i in range(1, a.reps + 1)]: errs.append(f"fisiere={len(files)}")
        lines = [f.read_bytes() for f in files]
        for i, ln in enumerate(lines, 1):
            if len(ln) != nn: errs.append(f"rep{i}:len={len(ln)}"); continue
            cnt = [ln.count(bytes([48 + d])) for d in range(10)]
            if sum(cnt) != nn: errs.append(f"rep{i}:caractere_invalide"); continue
            e = nn / 10
            chis.append(sum((c - e) ** 2 / e for c in cnt))
        dup = len(lines) - len(set(lines))
        if dup: errs.append(f"repetari_identice={dup}")
        rows.append(dict(lang=ld.name, method=md.name, reps=len(lines),
                         chi2_mean=round(sum(chis) / len(chis), 3) if chis else "",
                         frac_p_lt_01=round(sum(c > CHI2_P01 for c in chis) / len(chis), 3) if chis else "",
                         n_p_lt_001=sum(c > CHI2_P001 for c in chis),
                         status="OK" if not errs else "ERR", detalii=";".join(errs[:5])))
        bad += bool(errs)

w = csv.DictWriter(open(a.csv, "w", newline="") if a.csv else sys.stdout, fieldnames=list(rows[0]) if rows else [])
w.writeheader(); w.writerows(rows)
print(f"\n{len(rows)} fișiere, {bad} cu erori. (chi2 mediu așteptat ≈ 9; frac_p_lt_01 așteptat ≈ 0.01)", file=sys.stderr)
sys.exit(1 if bad else 0)
