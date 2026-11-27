#!/usr/bin/env perl
# perl perl/gen.pl     Env: N (4000000), REPS (50), OUT (../out). Doar module din nucleul Perl.
use strict; use warnings;
use Time::HiRes qw(time);
use File::Path qw(make_path);
use File::Basename qw(dirname);
use Cwd qw(abs_path);

my $N    = $ENV{N}    // 4000000;
my $REPS = $ENV{REPS} // 50;
my $root = $ENV{OUT}  // (dirname(abs_path($0)) . "/../out");
my $dir  = "$root/perl";
make_path($dir);

my %methods = (
    rand_floor        => [1, sub { my $s = shift; srand($s); [ map { int(rand(10)) } 1 .. $N ] }],
    rand_int_scaled   => [1, sub { my $s = shift; srand($s); [ map { int(rand() * 10) } 1 .. $N ] }],
    urandom_rejection => [0, sub {
        open(my $u, '<:raw', '/dev/urandom') or die "urandom: $!";
        my @o; my $buf;
        while (@o < $N) { read($u, $buf, 65536); push @o, map { $_ % 10 } grep { $_ < 250 } unpack('C*', $buf); }
        close $u; splice(@o, $N); \@o }],
);

open(my $tf, '>', "$dir/timings.csv") or die; print $tf "lang,method,rep,seed,seconds\n";
for my $name (sort keys %methods) {
    my ($seeded, $fn) = @{ $methods{$name} };
    make_path("$dir/$name");
    for my $rep (1 .. $REPS) {
        my $t0 = time; my $x = $fn->($rep); my $dt = time - $t0;
        die "lungime gresita" unless @$x == $N;
        open(my $f, '>:raw', sprintf("%s/%s/rep_%02d.txt", $dir, $name, $rep)) or die;
        print $f pack('C*', map { $_ + 48 } @$x); close $f;
        printf $tf "perl,%s,%d,%s,%.6f\n", $name, $rep, ($seeded ? $rep : 'NA'), $dt;
    }
    print "[perl] $name ok\n";
}
close $tf;
