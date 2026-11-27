// gcc -O2 -o gen gen.c && ./gen      Env: N (4000000), REPS (50), OUT (../out)
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static long N = 4000000;
static int REPS = 50;
typedef void (*gen_fn)(uint8_t *b, uint64_t seed);

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }

static void m_rand_mod(uint8_t *b, uint64_t s) { srand((unsigned)s); for (long i = 0; i < N; i++) b[i] = rand() % 10; }
static void m_rand_scaled(uint8_t *b, uint64_t s) { srand((unsigned)s); for (long i = 0; i < N; i++) b[i] = (uint8_t)(rand() / ((double)RAND_MAX + 1.0) * 10); }
static void m_random_mod(uint8_t *b, uint64_t s) { srandom((unsigned)s); for (long i = 0; i < N; i++) b[i] = random() % 10; }

// PCG32 (O'Neill) + Lemire (multiply-shift)
static uint64_t pst, pinc;
static uint32_t pcg32(void) {
    uint64_t old = pst; pst = old * 6364136223846793005ULL + pinc;
    uint32_t xs = (uint32_t)(((old >> 18u) ^ old) >> 27u), rot = (uint32_t)(old >> 59u);
    return (xs >> rot) | (xs << ((-rot) & 31));
}
static void m_pcg32(uint8_t *b, uint64_t s) {
    pst = 0; pinc = (54u << 1u) | 1u; pcg32(); pst += s; pcg32();
    for (long i = 0; i < N; i++) b[i] = (uint8_t)(((uint64_t)pcg32() * 10) >> 32);
}

// xoshiro256** seed via splitmix64
static uint64_t xs[4];
static uint64_t splitmix(uint64_t *x) { uint64_t z = (*x += 0x9e3779b97f4a7c15ULL); z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
static inline uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t xo(void) {
    uint64_t r = rotl(xs[1] * 5, 7) * 9, t = xs[1] << 17;
    xs[2] ^= xs[0]; xs[3] ^= xs[1]; xs[1] ^= xs[2]; xs[0] ^= xs[3]; xs[2] ^= t; xs[3] = rotl(xs[3], 45);
    return r;
}
static void m_xoshiro(uint8_t *b, uint64_t s) {
    for (int i = 0; i < 4; i++) xs[i] = splitmix(&s);
    for (long i = 0; i < N; i++) b[i] = (uint8_t)(((unsigned __int128)xo() * 10) >> 64);
}

static void m_urandom_reject(uint8_t *b, uint64_t s) {
    (void)s; FILE *f = fopen("/dev/urandom", "rb"); if (!f) { perror("urandom"); exit(1); }
    uint8_t buf[65536]; long i = 0;
    while (i < N) { size_t r = fread(buf, 1, sizeof buf, f); for (size_t j = 0; j < r && i < N; j++) if (buf[j] < 250) b[i++] = buf[j] % 10; }
    fclose(f);
}

typedef struct { const char *name; int seeded; gen_fn fn; } M;
static M ms[] = {
    {"rand_mod", 1, m_rand_mod}, {"rand_scaled", 1, m_rand_scaled}, {"random_mod", 1, m_random_mod},
    {"pcg32_lemire", 1, m_pcg32}, {"xoshiro256ss_lemire", 1, m_xoshiro}, {"urandom_rejection", 0, m_urandom_reject},
};

int main(void) {
    if (getenv("N")) N = atol(getenv("N"));
    if (getenv("REPS")) REPS = atoi(getenv("REPS"));
    const char *root = getenv("OUT") ? getenv("OUT") : "../out";
    char dir[1024], path[1100], cmd[1200];
    snprintf(dir, sizeof dir, "%s/c", root);
    snprintf(cmd, sizeof cmd, "mkdir -p '%s'", dir); if (system(cmd)) return 1;
    snprintf(path, sizeof path, "%s/timings.csv", dir);
    FILE *tf = fopen(path, "w"); fprintf(tf, "lang,method,rep,seed,seconds\n");
    uint8_t *b = malloc(N + 1);
    for (size_t k = 0; k < sizeof ms / sizeof *ms; k++) {
        snprintf(cmd, sizeof cmd, "mkdir -p '%s/%s'", dir, ms[k].name); if (system(cmd)) return 1;
        for (int rep = 1; rep <= REPS; rep++) {
            double t = now(); ms[k].fn(b, rep); double dt = now() - t;
            for (long i = 0; i < N; i++) b[i] += '0';
            snprintf(path, sizeof path, "%s/%s/rep_%02d.txt", dir, ms[k].name, rep);
            FILE *f = fopen(path, "wb"); fwrite(b, 1, N, f); fclose(f);
            if (ms[k].seeded) fprintf(tf, "c,%s,%d,%d,%.6f\n", ms[k].name, rep, rep, dt);
            else fprintf(tf, "c,%s,%d,NA,%.6f\n", ms[k].name, rep, dt);
        }
        printf("[c] %s ok\n", ms[k].name);
    }
    fclose(tf); free(b); return 0;
}
