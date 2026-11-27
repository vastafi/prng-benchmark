// Rulează: java java/Gen.java   (Java 17+; testat pe 21)
// Env: N (4000000), REPS (50), OUT (../out)
import java.io.*;
import java.nio.file.*;
import java.security.SecureRandom;
import java.util.*;
import java.util.concurrent.ThreadLocalRandom;
import java.util.random.RandomGenerator;
import java.util.random.RandomGeneratorFactory;

public class Gen {
    interface Fn { void run(long seed, byte[] b); }
    record M(String name, boolean seeded, Fn fn) {}

    static int N = Integer.parseInt(System.getenv().getOrDefault("N", "4000000"));
    static int REPS = Integer.parseInt(System.getenv().getOrDefault("REPS", "50"));

    static Fn gen(java.util.function.LongFunction<RandomGenerator> mk) {
        return (seed, b) -> { RandomGenerator g = mk.apply(seed); for (int i = 0; i < b.length; i++) b[i] = (byte) g.nextInt(10); };
    }

    public static void main(String[] a) throws Exception {
        List<M> ms = new ArrayList<>();
        ms.add(new M("random_nextInt", true, gen(Random::new)));
        ms.add(new M("random_nextDouble_floor", true, (s, b) -> { Random r = new Random(s); for (int i = 0; i < b.length; i++) b[i] = (byte) (int) (r.nextDouble() * 10); }));
        ms.add(new M("random_ints_stream", true, (s, b) -> { int[] x = new Random(s).ints(b.length, 0, 10).toArray(); for (int i = 0; i < b.length; i++) b[i] = (byte) x[i]; }));
        ms.add(new M("math_random_floor", false, (s, b) -> { for (int i = 0; i < b.length; i++) b[i] = (byte) (int) (Math.random() * 10); }));
        ms.add(new M("threadlocalrandom_nextInt", false, (s, b) -> { ThreadLocalRandom r = ThreadLocalRandom.current(); for (int i = 0; i < b.length; i++) b[i] = (byte) r.nextInt(10); }));
        ms.add(new M("securerandom_nextInt", false, (s, b) -> { SecureRandom r = new SecureRandom(); for (int i = 0; i < b.length; i++) b[i] = (byte) r.nextInt(10); }));
        ms.add(new M("securerandom_seeded_sha1prng", true, (s, b) -> { SecureRandom r; try { r = SecureRandom.getInstance("SHA1PRNG"); } catch (Exception e) { throw new RuntimeException(e); } r.setSeed(s); for (int i = 0; i < b.length; i++) b[i] = (byte) r.nextInt(10); }));
        ms.add(new M("splittablerandom_nextInt", true, (s, b) -> { SplittableRandom r = new SplittableRandom(s); for (int i = 0; i < b.length; i++) b[i] = (byte) r.nextInt(10); }));
        for (String alg : new String[]{"L64X128MixRandom", "Xoshiro256PlusPlus"}) {
            RandomGeneratorFactory<RandomGenerator> f = RandomGeneratorFactory.of(alg);
            ms.add(new M(alg.toLowerCase() + "_nextInt", true, gen(f::create)));
        }

        Path root = Paths.get(System.getenv().getOrDefault("OUT", "../out"), "java");
        Files.createDirectories(root);
        try (PrintWriter tf = new PrintWriter(Files.newBufferedWriter(root.resolve("timings.csv")))) {
            tf.println("lang,method,rep,seed,seconds");
            byte[] b = new byte[N];
            byte[] outb = new byte[N];
            for (M m : ms) {
                Files.createDirectories(root.resolve(m.name()));
                for (int rep = 1; rep <= REPS; rep++) {
                    long t0 = System.nanoTime();
                    m.fn().run(rep, b);
                    double dt = (System.nanoTime() - t0) / 1e9;
                    for (int i = 0; i < N; i++) outb[i] = (byte) (b[i] + '0');
                    Files.write(root.resolve(m.name()).resolve(String.format("rep_%02d.txt", rep)), outb);
                    tf.printf(Locale.ROOT, "java,%s,%d,%s,%.6f%n", m.name(), rep, m.seeded() ? String.valueOf(rep) : "NA", dt);
                }
                System.out.println("[java] " + m.name() + " ok");
            }
        }
    }
}
