// cargo run --release --manifest-path rust/Cargo.toml     Env: N, REPS, OUT (../out)
use rand::rngs::{SmallRng, StdRng};
use rand::{Rng, SeedableRng};
use rand_chacha::ChaCha20Rng;
use rand_pcg::Pcg64Mcg;
use rand_xoshiro::Xoshiro256PlusPlus;
use std::fs::{self, File};
use std::io::{BufWriter, Write};
use std::path::PathBuf;
use std::time::Instant;

type Fill = Box<dyn Fn(u64, &mut [u8])>;

fn seeded<R: Rng + SeedableRng>() -> Fill {
    Box::new(|s, b| {
        let mut r = R::seed_from_u64(s);
        for x in b.iter_mut() { *x = r.random_range(0..10u8); }
    })
}

fn main() {
    let n: usize = std::env::var("N").ok().and_then(|v| v.parse().ok()).unwrap_or(4_000_000);
    let reps: u64 = std::env::var("REPS").ok().and_then(|v| v.parse().ok()).unwrap_or(50);
    let root = PathBuf::from(std::env::var("OUT").unwrap_or_else(|_| "../out".into()));
    let dir = root.join("rust");
    fs::create_dir_all(&dir).unwrap();

    let methods: Vec<(&str, bool, Fill)> = vec![
        ("stdrng_chacha12", true, seeded::<StdRng>()),
        ("smallrng", true, seeded::<SmallRng>()),
        ("chacha20", true, seeded::<ChaCha20Rng>()),
        ("pcg64mcg", true, seeded::<Pcg64Mcg>()),
        ("xoshiro256pp", true, seeded::<Xoshiro256PlusPlus>()),
        ("random_f64_floor", true, Box::new(|s, b| {
            let mut r = StdRng::seed_from_u64(s);
            for x in b.iter_mut() { *x = ((r.random::<f64>() * 10.0) as u8).min(9); }
        })),
        ("thread_rng", false, Box::new(|_, b| {
            let mut r = rand::rng();
            for x in b.iter_mut() { *x = r.random_range(0..10u8); }
        })),
        ("getrandom_reject", false, Box::new(|_, b| {
            let mut buf = vec![0u8; 65536];
            let mut i = 0;
            while i < b.len() {
                getrandom::fill(&mut buf).unwrap();
                for &v in &buf { if v < 250 && i < b.len() { b[i] = v % 10; i += 1; } }
            }
        })),
    ];

    let mut tf = BufWriter::new(File::create(dir.join("timings.csv")).unwrap());
    writeln!(tf, "lang,method,rep,seed,seconds").unwrap();
    let mut b = vec![0u8; n];
    let mut line = vec![0u8; n];
    for (name, is_seeded, f) in &methods {
        fs::create_dir_all(dir.join(name)).unwrap();
        for rep in 1..=reps {
            let t0 = Instant::now();
            f(rep, &mut b);
            let dt = t0.elapsed().as_secs_f64();
            for i in 0..n { line[i] = b[i] + b'0'; }
            fs::write(dir.join(name).join(format!("rep_{rep:02}.txt")), &line).unwrap();
            let seed = if *is_seeded { rep.to_string() } else { "NA".into() };
            writeln!(tf, "rust,{name},{rep},{seed},{dt:.6}").unwrap();
        }
        println!("[rust] {name} ok");
    }
}
