# julia -O3 julia/gen.jl     Env: N (4000000), REPS (50), OUT (../out)
using Random

const N    = parse(Int, get(ENV, "N", "4000000"))
const REPS = parse(Int, get(ENV, "REPS", "50"))
const OUT  = joinpath(get(ENV, "OUT", joinpath(@__DIR__, "..", "out")), "julia")
mkpath(OUT)

# fiecare metodă: (nume, seeded, f(seed, n))
methods = [
    ("xoshiro_rand_range",  true,  (s, n) -> rand(Xoshiro(s), 0:9, n)),
    ("mt_rand_range",       true,  (s, n) -> rand(MersenneTwister(s), 0:9, n)),
    ("xoshiro_floor",       true,  (s, n) -> floor.(Int, rand(Xoshiro(s), n) .* 10)),
    ("xoshiro_loop",        true,  (s, n) -> (r = Xoshiro(s); [rand(r, 0:9) for _ in 1:n])),
    ("xoshiro_1_10_minus1", true,  (s, n) -> rand(Xoshiro(s), 1:10, n) .- 1),
    ("randdevice",          false, (s, n) -> rand(RandomDevice(), 0:9, n)),
    ("default_rng",         false, (s, n) -> rand(0:9, n)),
]

tofile(x) = String(UInt8.(x .+ 48))

open(joinpath(OUT, "timings.csv"), "w") do tf
    println(tf, "lang,method,rep,seed,seconds")
    for (name, seeded, f) in methods
        f(1, 1000)  # warm-up JIT
        mkpath(joinpath(OUT, name))
        for rep in 1:REPS
            t = time_ns()
            x = f(rep, N)
            dt = (time_ns() - t) / 1e9
            @assert length(x) == N
            write(joinpath(OUT, name, "rep_" * lpad(rep, 2, '0') * ".txt"), tofile(x))
            println(tf, "julia,$name,$rep,$(seeded ? rep : "NA"),$(round(dt, digits=6))")
        end
        println("[julia] $name ok")
    end
end
