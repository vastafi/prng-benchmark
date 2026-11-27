<?php
// php php/gen.php     Env: N (4000000), REPS (50), OUT (../out). PHP 8.2+ pentru Random\Randomizer.
ini_set('memory_limit', '-1');
error_reporting(E_ALL & ~E_DEPRECATED);
ini_set('display_errors', 'stderr');
$N = (int)(getenv('N') ?: 4000000);
$REPS = (int)(getenv('REPS') ?: 50);

$root = getenv('OUT') ?: __DIR__ . '/../out';
$dir = "$root/php";
@mkdir($dir, 0777, true);

function fill(callable $f, int $N): array { $a = []; for ($i = 0; $i < $N; $i++) $a[] = $f(); return $a; }

$methods = [
  'rand_fn'            => [true,  function ($s, $N) { mt_srand($s); return fill(fn() => rand(0, 9), $N); }],
  'mt_rand_fn'         => [true,  function ($s, $N) { mt_srand($s); return fill(fn() => mt_rand(0, 9), $N); }],
  'random_int_fn'      => [false, function ($s, $N) { return fill(fn() => random_int(0, 9), $N); }],
  'lcg_value_floor'    => [false, function ($s, $N) { return fill(fn() => (int)floor(lcg_value() * 10), $N); }],
  'random_bytes_reject'=> [false, function ($s, $N) {
      $out = [];
      while (count($out) < $N) { foreach (unpack('C*', random_bytes(65536)) as $v) { if ($v < 250 && count($out) < $N) $out[] = $v % 10; } }
      return $out; }],
];
if (class_exists('Random\Randomizer')) {
  $methods['randomizer_mt19937']  = [true,  function ($s, $N) { $r = new Random\Randomizer(new Random\Engine\Mt19937($s)); return fill(fn() => $r->getInt(0, 9), $N); }];
  $methods['randomizer_pcg64']    = [true,  function ($s, $N) { $r = new Random\Randomizer(new Random\Engine\PcgOneseq128XslRr64($s)); return fill(fn() => $r->getInt(0, 9), $N); }];
  $methods['randomizer_xoshiro']  = [true,  function ($s, $N) { $r = new Random\Randomizer(new Random\Engine\Xoshiro256StarStar($s)); return fill(fn() => $r->getInt(0, 9), $N); }];
  $methods['randomizer_secure']   = [false, function ($s, $N) { $r = new Random\Randomizer(new Random\Engine\Secure()); return fill(fn() => $r->getInt(0, 9), $N); }];
}

$tf = fopen("$dir/timings.csv", 'w');
fwrite($tf, "lang,method,rep,seed,seconds\n");
foreach ($methods as $name => [$seeded, $fn]) {
  @mkdir("$dir/$name", 0777, true);
  for ($rep = 1; $rep <= $REPS; $rep++) {
    $t0 = hrtime(true);
    $x = $fn($rep, $N);
    $dt = (hrtime(true) - $t0) / 1e9;
    file_put_contents(sprintf("%s/%s/rep_%02d.txt", $dir, $name, $rep), implode('', $x));
    fwrite($tf, sprintf("php,%s,%d,%s,%.6f\n", $name, $rep, $seeded ? $rep : 'NA', $dt));
  }
  echo "[php] $name ok\n";
}
fclose($tf);
