#!/usr/bin/env python3
"""Generează REPS repetări x N cifre (0..9) cu mai multe metode Python.
Env: N (4000000), REPS (50), OUT (../out)."""
import os, random, secrets, time
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

N = int(os.environ.get("N", 4_000_000))
REPS = int(os.environ.get("REPS", 50))
ROOT = Path(os.environ.get("OUT", Path(__file__).resolve().parent.parent / "out"))
LANG = "python"
OUT = ROOT / LANG


def line(x):
    if np is not None and isinstance(x, np.ndarray):
        return (x.astype(np.uint8) + 48).tobytes().decode("ascii")
    return "".join(map(str, x))


# ---- modulul standard `random` (Mersenne Twister) ----
def random_randint(seed):
    f = random.Random(seed).randint
    return [f(0, 9) for _ in range(N)]

def random_randrange(seed):
    f = random.Random(seed).randrange
    return [f(10) for _ in range(N)]

def random_choices(seed):
    return random.Random(seed).choices(range(10), k=N)

def random_floor(seed):
    f = random.Random(seed).random
    return [int(f() * 10) for _ in range(N)]

# ---- modulul `secrets` / OS CSPRNG ----
def secrets_randbelow(seed):
    f = secrets.randbelow
    return [f(10) for _ in range(N)]

def secrets_systemrandom_randint(seed):
    f = random.SystemRandom().randint
    return [f(0, 9) for _ in range(N)]

def urandom_rejection(seed):
    out = bytearray()
    while len(out) < N:
        out += bytes(b % 10 for b in os.urandom(N) if b < 250)
    return list(out[:N])

METHODS = {
    "random_randint": (random_randint, True),
    "random_randrange": (random_randrange, True),
    "random_choices": (random_choices, True),
    "random_floor": (random_floor, True),
    "secrets_randbelow": (secrets_randbelow, False),
    "secrets_systemrandom_randint": (secrets_systemrandom_randint, False),
    "urandom_rejection": (urandom_rejection, False),
}

if np is not None:
    def np_default_rng_integers(seed):
        return np.random.default_rng(seed).integers(0, 10, N, dtype=np.int8)
    def np_randomstate_randint(seed):
        return np.random.RandomState(seed).randint(0, 10, N)
    def np_mt19937_integers(seed):
        return np.random.Generator(np.random.MT19937(seed)).integers(0, 10, N, dtype=np.int8)
    def np_philox_integers(seed):
        return np.random.Generator(np.random.Philox(seed)).integers(0, 10, N, dtype=np.int8)
    def np_sfc64_integers(seed):
        return np.random.Generator(np.random.SFC64(seed)).integers(0, 10, N, dtype=np.int8)
    def np_choice(seed):
        return np.random.default_rng(seed).choice(10, N)
    def np_floor_random(seed):
        return np.floor(np.random.default_rng(seed).random(N) * 10).astype(np.int8)
    METHODS.update({
        "np_default_rng_integers": (np_default_rng_integers, True),
        "np_randomstate_randint": (np_randomstate_randint, True),
        "np_mt19937_integers": (np_mt19937_integers, True),
        "np_philox_integers": (np_philox_integers, True),
        "np_sfc64_integers": (np_sfc64_integers, True),
        "np_choice": (np_choice, True),
        "np_floor_random": (np_floor_random, True),
    })


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "timings.csv", "w") as tf:
        tf.write("lang,method,rep,seed,seconds\n")
        for name, (fn, seeded) in METHODS.items():
            (OUT / name).mkdir(parents=True, exist_ok=True)
            for rep in range(1, REPS + 1):
                t = time.perf_counter()
                x = fn(rep)
                dt = time.perf_counter() - t
                assert len(x) == N
                (OUT / name / f"rep_{rep:02d}.txt").write_text(line(x))
                tf.write(f"{LANG},{name},{rep},{rep if seeded else 'NA'},{dt:.6f}\n")
            print(f"[python] {name} ok", flush=True)


if __name__ == "__main__":
    main()
