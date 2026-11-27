# ruby ruby/gen.rb     Env: N (4000000), REPS (50), OUT (../out)
require "securerandom"
require "fileutils"

N    = (ENV["N"] || 4_000_000).to_i
REPS = (ENV["REPS"] || 50).to_i
ROOT = ENV["OUT"] || File.join(__dir__, "..", "out")
DIR  = File.join(ROOT, "ruby")
FileUtils.mkdir_p(DIR)

METHODS = {
  "random_new_rand"        => [true,  ->(s) { r = Random.new(s); Array.new(N) { r.rand(10) } }],
  "random_new_bytes_reject" => [true, ->(s) { r = Random.new(s); o = []; while o.size < N; r.bytes(65536).bytes.each { |b| o << b % 10 if b < 250 }; end; o.first(N) }],
  "kernel_srand_rand"      => [true,  ->(s) { srand(s); Array.new(N) { rand(10) } }],
  "securerandom_number"    => [false, ->(s) { Array.new(N) { SecureRandom.random_number(10) } }],
  "random_urandom_bytes_reject" => [false, ->(s) { o = []; while o.size < N; Random.urandom(65536).bytes.each { |b| o << b % 10 if b < 250 }; end; o.first(N) }],
}

File.open(File.join(DIR, "timings.csv"), "w") do |tf|
  tf.puts "lang,method,rep,seed,seconds"
  METHODS.each do |name, (seeded, fn)|
    FileUtils.mkdir_p(File.join(DIR, name))
    (1..REPS).each do |rep|
      t0 = Process.clock_gettime(Process::CLOCK_MONOTONIC)
      x = fn.call(rep)
      dt = Process.clock_gettime(Process::CLOCK_MONOTONIC) - t0
      raise "lungime gresita" unless x.size == N
      File.binwrite(File.join(DIR, name, format("rep_%02d.txt", rep)), x.map { |d| d + 48 }.pack("C*"))
      tf.puts format("ruby,%s,%d,%s,%.6f", name, rep, seeded ? rep.to_s : "NA", dt)
    end
    puts "[ruby] #{name} ok"
  end
end
