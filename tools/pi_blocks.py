#!/usr/bin/env python3
"""Împarte zecimalele lui π în blocuri consecutive de N cifre (implicit 50 x 4.000.000 = 200.000.000 zecimale).

Bloc k (1..BLOCKS) = zecimalele (k-1)*N+1 ... k*N de după virgulă (fără "3" din față).
Ieșire (același contract ca generatoarele): out/pi/pi_decimals/rep_01.txt ... rep_50.txt  (N cifre, fără newline)
plus out/pi/blocks.csv (rep, prima/ultima poziție, sha256, sursă).

Surse (--source):
  mit         descarcă DOAR începutul din pi-billion.txt (HTTP Range, ~200 MB pentru 50x4M):
              https://stuff.mit.edu/afs/sipb/contrib/pi/pi-billion.txt   (1.000.000.001 cifre, cu "3" în față)
  file        fișier local text (--file); ignoră tot ce nu e cifră; primul "3" se sare (vezi --keep-integer)
  pidelivery  API Google https://api.pi.delivery/v1/pi (cerere cu start/numberOfDigits; lent pentru 50M: ~mii de cereri)
  compute     calcul local Chudnovsky (gmpy2 dacă e instalat, altfel int Python; lent peste ~10M cifre fără gmpy2)

Verificare (--verify, implicit pornită): compară 20 de poziții aleatoare (100 cifre fiecare) cu api.pi.delivery.
Exemple:
  python3 tools/pi_blocks.py --source mit
  python3 tools/pi_blocks.py --source file --file pi-billion.txt --offset 0
  python3 tools/pi_blocks.py --source compute --blocks 2 --n 100000   # test mic
"""
import argparse, hashlib, json, math, os, random, sys, urllib.request
from pathlib import Path

MIT_URL = "https://stuff.mit.edu/afs/sipb/contrib/pi/pi-billion.txt"
API = "https://api.pi.delivery/v1/pi?start={s}&numberOfDigits={n}"

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--source", choices=["mit", "file", "pidelivery", "compute"], default="mit")
ap.add_argument("--file"); ap.add_argument("--keep-integer", action="store_true", help="fișierul NU conține '3' în față (începe cu zecimale)")
ap.add_argument("--n", type=int, default=4_000_000, help="cifre pe bloc")
ap.add_argument("--blocks", type=int, default=50)
ap.add_argument("--offset", type=int, default=0, help="zecimale de sărit înainte de primul bloc")
ap.add_argument("--out", default=os.environ.get("OUT", str(Path(__file__).resolve().parent.parent / "out")))
ap.add_argument("--no-verify", action="store_true")
a = ap.parse_args()
need = a.offset + a.n * a.blocks          # zecimale necesare

def get(url, rng=None):
    req = urllib.request.Request(url, headers={"User-Agent": "rng-benchmark/1.0", **({"Range": rng} if rng else {})})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def from_mit():
    data = get(MIT_URL, f"bytes=0-{need + 1}")           # "3." + zecimale
    s = data.decode("ascii")
    assert s.startswith("3."), "format neașteptat"
    return s[2:2 + need]

def from_file():
    keep_int = not a.keep_integer
    out, got, skipped = [], 0, not keep_int
    with open(a.file, "rb") as f:
        while got < need:
            chunk = f.read(1 << 22)
            if not chunk: break
            d = bytes(c for c in chunk if 48 <= c <= 57)
            if not skipped and d: d = d[1:]; skipped = True
            out.append(d[: need - got]); got += len(out[-1])
    s = b"".join(out).decode("ascii")
    return s


def from_api():
    parts, step = [], 1000
    for s0 in range(0, need, step):
        parts.append(json.loads(get(API.format(s=s0, n=min(step, need - s0))))["content"])
        if (s0 // step) % 500 == 0: print(f"  api {s0}/{need}", file=sys.stderr)
    return "".join(parts)


def from_compute():
    try:
        import gmpy2
        isqrt, mpz = gmpy2.isqrt, gmpy2.mpz
    except ImportError:
        isqrt, mpz = math.isqrt, int
    digits = need + 20
    # Chudnovsky cu binary splitting
    C3_24 = mpz(640320) ** 3 // 24
    def bs(a, b):
        if b - a == 1:
            if a == 0: Pab = Qab = mpz(1)
            else:
                Pab = mpz((6 * a - 5) * (2 * a - 1) * (6 * a - 1)); Qab = mpz(a) * a * a * C3_24
            Tab = Pab * (13591409 + 545140134 * a)
            return Pab, Qab, -Tab if a & 1 else Tab
        m = (a + b) // 2
        Pam, Qam, Tam = bs(a, m); Pmb, Qmb, Tmb = bs(m, b)
        return Pam * Pmb, Qam * Qmb, Qmb * Tam + Pam * Tmb
    sys.setrecursionlimit(10000)
    terms = digits // 14 + 2
    _, Q, T = bs(0, terms)
    one = mpz(10) ** digits
    pi = (Q * 426880 * isqrt(10005 * one * one)) // T      # = pi * 10^digits
    return str(pi)[1:1 + need]                             # sare "3"


s = {"mit": from_mit, "file": from_file, "pidelivery": from_api, "compute": from_compute}[a.source]()
if len(s) < need or not s.isdigit():
    sys.exit(f"Am primit {len(s)} cifre, necesare {need}.")
print(f"{need} zecimale obținute din '{a.source}'. Început: 3.{s[:20]}", file=sys.stderr)

if not a.no_verify:                                       # verificare încrucișată cu un API independent
    rnd = random.Random(314159)
    bad = 0
    positions = [0] + [rnd.randrange(0, need - 100) for _ in range(19)]
    for p in positions:
        ref = json.loads(get(API.format(s=p + 1, n=100)))["content"]   # start=0 e cifra "3"; zecimala 1 = start 1
        if ref != s[p:p + 100]: bad += 1; print(f"  DIFERIT la zecimala {p + 1}", file=sys.stderr)
    print(f"Verificare vs pi.delivery: {len(positions) - bad}/{len(positions)} poziții identice", file=sys.stderr)
    if bad: sys.exit("Verificarea a eșuat.")

d = Path(a.out) / "pi" / "pi_decimals"
d.mkdir(parents=True, exist_ok=True)
with open(Path(a.out) / "pi" / "blocks.csv", "w") as bf:
    bf.write("rep,first_decimal,last_decimal,sha256,source\n")
    for k in range(1, a.blocks + 1):
        lo = a.offset + (k - 1) * a.n
        blk = s[lo:lo + a.n]
        (d / f"rep_{k:02d}.txt").write_text(blk)
        bf.write(f"{k},{lo + 1},{lo + a.n},{hashlib.sha256(blk.encode()).hexdigest()},{a.source}\n")
print(f"Scris {a.blocks} fișiere în {d}")
