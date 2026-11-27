% octave --no-gui --eval "run('octave/gen.m')"    Env: N (4000000), REPS (50), OUT (out)
% GNU Octave nu are rng()/Philox/Threefry ca MATLAB: are Mersenne Twister ('twister') și vechiul generator RANLIB ('seed').
% Rezultatele sunt etichetate "octave", NU "matlab" (generatoarele sunt implementate diferit).
1;
function x = o_randi(s, N, mode)
  rand(mode, s); x = randi([0 9], 1, N);
end
function x = o_floor(s, N, mode)
  rand(mode, s); x = min(floor(rand(1, N) * 10), 9);
end

N = str2double(getenv('N')); if isnan(N), N = 4000000; end
REPS = str2double(getenv('REPS')); if isnan(REPS), REPS = 50; end
root = getenv('OUT'); if isempty(root), root = 'out'; end
out = fullfile(root, 'octave'); if ~exist(out, 'dir'), mkdir(out); end

modes = {'twister', 'seed'};
names = {}; kinds = {}; ms = {};
for k = 1:numel(modes)
  names{end+1} = ['randi_' modes{k}];       kinds{end+1} = 'randi'; ms{end+1} = modes{k};
  names{end+1} = ['floor_rand_' modes{k}];  kinds{end+1} = 'floor'; ms{end+1} = modes{k};
end

tf = fopen(fullfile(out, 'timings.csv'), 'w');
fprintf(tf, 'lang,method,rep,seed,seconds\n');
for m = 1:numel(names)
  mdir = fullfile(out, names{m}); if ~exist(mdir, 'dir'), mkdir(mdir); end
  for rep = 1:REPS
    tic;
    if strcmp(kinds{m}, 'randi'), x = o_randi(rep, N, ms{m}); else, x = o_floor(rep, N, ms{m}); end
    dt = toc;
    assert(numel(x) == N);
    fid = fopen(fullfile(mdir, sprintf('rep_%02d.txt', rep)), 'w');
    fwrite(fid, char(double(x(:)') + 48), 'char'); fclose(fid);
    fprintf(tf, 'octave,%s,%d,%d,%.6f\n', names{m}, rep, rep, dt);
  end
  fprintf('[octave] %s ok\n', names{m});
end
fclose(tf);
