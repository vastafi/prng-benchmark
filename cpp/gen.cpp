// g++ -O2 -std=c++17 -o gen gen.cpp && ./gen     Env: N, REPS, OUT (../out)
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <random>
#include <string>
#include <vector>

using Buf = std::vector<uint8_t>;

template <class Eng> void uid(uint64_t seed, Buf &b) {
    Eng e(static_cast<typename Eng::result_type>(seed));
    std::uniform_int_distribution<int> d(0, 9);
    for (auto &x : b) x = (uint8_t)d(e);
}
template <class Eng> void modulo(uint64_t seed, Buf &b) {
    Eng e(static_cast<typename Eng::result_type>(seed));
    for (auto &x : b) x = (uint8_t)(e() % 10);
}
template <class Eng> void canonical(uint64_t seed, Buf &b) {
    Eng e(static_cast<typename Eng::result_type>(seed));
    for (auto &x : b) { int v = (int)std::floor(std::generate_canonical<double, 53>(e) * 10); x = (uint8_t)(v > 9 ? 9 : v); }
}
static void random_device_uid(uint64_t, Buf &b) {
    std::random_device rd; std::uniform_int_distribution<int> d(0, 9);
    for (auto &x : b) x = (uint8_t)d(rd);
}

// minstd_rand are perioada 2^31-2; seed-urile 1..50 dau serii care se suprapun (verificat pe date).
// Pozitiile de start se distanteaza egal in ciclu: seed = 48271^(rep*floor((m-1)/50)) mod m.
static void minstd_spread(uint64_t rep, Buf &b) {
    const uint64_t m = 2147483647ULL;
    const uint64_t step = (m - 1) / 50;
    // rep 1..50: rep*step (ca in v1.0); rep 51..: la jumatatea dintre pozitiile existente
    uint64_t e = rep <= 50 ? rep * step : (rep - 50) * step + step / 2, s = 1, base = 48271;
    while (e) { if (e & 1) s = s * base % m; base = base * base % m; e >>= 1; }
    uid<std::minstd_rand>(s, b);
}
struct M { std::string name; bool seeded; std::function<void(uint64_t, Buf &)> fn; };

int main() {
    size_t N = getenv("N") ? std::stoul(getenv("N")) : 4000000;
    int REPS = getenv("REPS") ? std::stoi(getenv("REPS")) : 50;
    std::filesystem::path dir = std::filesystem::path(getenv("OUT") ? getenv("OUT") : "../out") / "cpp";
    std::filesystem::create_directories(dir);
    std::vector<M> ms = {
        {"mt19937_uid", true, uid<std::mt19937>},
        {"mt19937_64_uid", true, uid<std::mt19937_64>},
        {"minstd_rand_uid", true, minstd_spread},
        {"ranlux48_uid", true, uid<std::ranlux48>},
        {"knuth_b_uid", true, uid<std::knuth_b>},
        {"mt19937_modulo", true, modulo<std::mt19937>},
        {"mt19937_canonical_floor", true, canonical<std::mt19937_64>},
        {"random_device_uid", false, random_device_uid},
    };
    std::ofstream tf(dir / "timings.csv");
    tf << "lang,method,rep,seed,seconds\n";
    Buf b(N);
    std::string line(N + 1, '\n');
    const char *only = getenv("ONLY");
    for (auto &m : ms) {
        if (only && (std::string(",") + only + ",").find("," + m.name + ",") == std::string::npos) continue;
        std::filesystem::create_directories(dir / m.name);
        for (int rep = 1; rep <= REPS; rep++) {
            auto t0 = std::chrono::steady_clock::now();
            m.fn(rep, b);
            double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            for (size_t i = 0; i < N; i++) line[i] = (char)('0' + b[i]);
            char fn[32]; snprintf(fn, sizeof fn, "rep_%02d.txt", rep);
            std::ofstream f(dir / m.name / fn, std::ios::binary);
            f.write(line.data(), N);
            char buf[160];
            snprintf(buf, sizeof buf, "cpp,%s,%d,%s,%.6f\n", m.name.c_str(), rep, m.seeded ? std::to_string(rep).c_str() : "NA", dt);
            tf << buf;
        }
        printf("[cpp] %s ok\n", m.name.c_str());
    }
}
