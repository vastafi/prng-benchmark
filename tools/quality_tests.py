#!/usr/bin/env python3
"""Teste suplimentare față de chi² pe frecvențe (necesită numpy). Pentru fiecare metodă, pe primele --sample repetări:
  pairs    chi² pe perechi de cifre consecutive (df=99)
  triples  chi² pe tripleți neimbricați (df=999)
  autocorr z pe corelația la întârzierile 1..8 (max |z|)
  overlap  fracțiunea de ferestre de 16 cifre (eșantionate) dintr-o repetare care apar în altă repetare (suprapunere de serii)
Ieșire: CSV cu frac_p_lt_01 per test. La un generator bun, frac ≈ 0,01 și overlap = 0.
Folosire: python3 tools/quality_tests.py out [--sample 5] [--lang excel] [--csv quality.csv]"""
import argparse, csv, math, sys
from pathlib import Path
import numpy as np

def chi2_sf(x, k):  # funcția de supraviețuire chi² (gamma incompletă regularizată)
    a, x = k / 2.0, x / 2.0
    if x <= 0: return 1.0
    if x < a + 1:
        s = t = 1.0 / a; n = a
        for _ in range(2000):
            n += 1; t *= x / n; s += t
            if abs(t) < abs(s) * 1e-15: break
        return 1.0 - s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    b = x + 1 - a; c = 1e300; d = 1 / b; h = d
    for i in range(1, 2000):
        an = -i * (i - a); b += 2; d = an * d + b; d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c; c = 1e-300 if abs(c) < 1e-300 else c; d = 1 / d; dl = d * c; h *= dl
        if abs(dl - 1) < 1e-15: break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h

def chi2_counts(cnt, expected):
    return float(((cnt - expected) ** 2 / expected).sum())

def tests(v):
    n = len(v); r = {}
    p = np.bincount(v[:-1].astype(np.int64) * 10 + v[1:], minlength=100)
    r["pairs"] = chi2_sf(chi2_counts(p, (n - 1) / 100), 99)
    m = n // 3; t = v[:3 * m].reshape(m, 3).astype(np.int64)
    r["triples"] = chi2_sf(chi2_counts(np.bincount(t[:, 0] * 100 + t[:, 1] * 10 + t[:, 2], minlength=1000), m / 1000), 999)
    x = v.astype(np.float64) - 4.5; var = 8.25; mz = 0.0
    for k in range(1, 9):
        z = float((x[:-k] * x[k:]).sum()) / (var * math.sqrt(n - k)); mz = max(mz, abs(z))
    r["autocorr"] = min(1.0, math.erfc(mz / math.sqrt(2)) * 8)  # p aprox. cu Bonferroni pe 8 întârzieri
    return r

def windows(v, w=16):
    n = len(v) - w + 1; acc = np.zeros(n, dtype=np.int64)
    for j in range(w): acc = acc * 10 + v[j:j + n]
    return acc

ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--sample", type=int, default=5)
ap.add_argument("--lang"); ap.add_argument("--csv"); a = ap.parse_args()
rows = []
for ld in sorted(p for p in Path(a.root).iterdir() if p.is_dir() and p.name != "pi" and (not a.lang or p.name == a.lang)):
    for md in sorted(p for p in ld.iterdir() if p.is_dir()):
        files = sorted(md.glob("rep_*.txt"))[:a.sample]
        vs = [np.frombuffer(f.read_bytes(), dtype=np.uint8).astype(np.int64) - 48 for f in files]
        res = [tests(v) for v in vs]
        ov = 0.0
        if len(vs) > 1:
            ws = [windows(v) for v in vs]; hit = tot = 0
            for i in range(len(ws)):
                probe = ws[i][::997]; 
                for j in range(len(ws)):
                    if i != j: hit += int(np.isin(probe, ws[j]).sum()); tot += len(probe)
            ov = hit / tot
        row = dict(lang=ld.name, method=md.name, reps=len(vs))
        for k in ("pairs", "triples", "autocorr"):
            row["frac_p_lt_01_" + k] = round(sum(r[k] < 0.01 for r in res) / len(res), 3)
        row["overlap"] = round(ov, 4); rows.append(row); print(row, file=sys.stderr)
w = csv.DictWriter(open(a.csv, "w", newline="") if a.csv else sys.stdout, fieldnames=list(rows[0]) if rows else [])
w.writeheader(); w.writerows(rows)
