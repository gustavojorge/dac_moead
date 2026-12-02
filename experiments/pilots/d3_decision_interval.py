import math
import re
import statistics as st
from collections import defaultdict

from common import base_parser, d5_bounds, extremes, hv_2d, kendall, prepare, run_jobs, with_budget

CHECKPOINTS = [10000, 50000, 100000, 200000, 300000, 400000, 500000, 600000, 700000, 800000, 900000]
OFFSETS = [0, 1, 2, 5, 10, 25, 50]
KS = [1, 2, 5, 10, 25, 50]
PHASES = ["início (10-50 mil)", "meio (100-400 mil)", "fim (500-900 mil)"]


def phase(cp):
    return PHASES[0] if cp <= 50000 else (PHASES[1] if cp <= 400000 else PHASES[2])


def patch(crossovers, mutations):
    cxs = ", ".join(f'"{c}"' for c in crossovers)
    mus = ", ".join(f'"{m}"' for m in mutations)
    cps = ", ".join(map(str, CHECKPOINTS))
    offs = ", ".join(map(str, OFFSETS))
    return {
        "src/metaheuristics/moead/moead.cpp": [
            ("#include <random>\n", "#include <random>\n#include <fstream>\n#include <string>\n#include <unistd.h>\n#include <sys/wait.h>\n"),
            ("""  ofstream infoRun(root_folder + "infoRun.txt");

  while (countRevalue < stop_criteria) {
""", f"""  ofstream infoRun(root_folder + "infoRun.txt");

  vector<int> checkpoints = {{{cps}}};
  vector<string> cxs = {{{cxs}}};
  vector<string> mus = {{{mus}}};
  vector<int> offsets = {{{offs}}};
  int next_cp = 0;
  bool is_child = false;
  int child_g0 = 0;
  ofstream kout;
  string base_root = root_folder;

  while (countRevalue < stop_criteria) {{

    if (!is_child && next_cp < (int) checkpoints.size() && countRevalue >= checkpoints[next_cp]) {{
      infoRun.flush();
      cout.flush();
      int nforks = 0;
      for (int c = 0; c < (int) cxs.size() && !is_child; c++) {{
        for (int m = 0; m < (int) mus.size() && !is_child; m++) {{
          for (int rep = 0; rep < 2 && !is_child; rep++) {{
            pid_t pid = fork();
            if (pid == 0) {{
              is_child = true;
              child_g0 = generation;
              crossover_type = cxs[c];
              mutation_type = mus[m];
              crossover_operator = crossover;
              if (crossover_type == "blockswap") crossover_operator = block_swap_crossover;
              else if (crossover_type == "blockcopy") crossover_operator = block_copy_crossover;
              unsigned int seed = 1000003u * (next_cp + 1) + 7919u * (c * 3 + m) + 104729u * rep + (unsigned int) getpid();
              srand(seed);
              gen.seed(seed);
              kout.open(base_root + "k_" + to_string(checkpoints[next_cp]) + "_" + cxs[c] + "_" + mus[m] + "_" + to_string(rep) + ".txt");
              root_folder = "/nonexistent_kprobe/";
            }} else {{
              nforks++;
            }}
          }}
        }}
      }}
      if (!is_child) {{
        for (int w = 0; w < nforks; w++) wait(nullptr);
        next_cp++;
      }}
    }}

    if (is_child) {{
      int off = generation - child_g0;
      if (find(offsets.begin(), offsets.end(), off) != offsets.end()) {{
        for (const auto sol : pareto->getElementos()) {{
          kout << off << " " << countRevalue << " " << sol->fitness.first << " " << sol->fitness.second << "\\n";
        }}
      }}
      if (off >= offsets.back()) {{
        kout.close();
        _exit(0);
      }}
    }}
"""),
        ],
    }


def load(out, inst):
    data = []
    for f in out.glob(f"runs/{inst}/*/k_*.txt"):
        m = re.match(r"k_(\d+)_(\w+?)_(\w+)_(\d)\.txt", f.name)
        archive = defaultdict(list)
        for line in open(f):
            parts = line.split()
            if len(parts) == 4:
                archive[int(parts[0])].append((-float(parts[2]), float(parts[3])))
        if OFFSETS[-1] in archive:
            data.append((f.parent.name, int(m[1]), f"{m[2]}_{m[3]}", int(m[4]), archive))
    return data


def deltas(data, bounds, ref):
    result = {}
    for run, cp, pair, rep, archive in data:
        h0 = hv_2d(archive[0], *bounds, ref=ref)
        result[(run, cp, pair, rep)] = (h0, {k: hv_2d(archive[k], *bounds, ref=ref) - h0 for k in KS})
    return result


def k_table(d):
    pairs = sorted({k[2] for k in d})
    groups = sorted({(k[0], k[1]) for k in d})
    zero, rep_tau, pred_tau = defaultdict(list), defaultdict(list), defaultdict(list)
    for run, cp in groups:
        if not all((run, cp, p, r) in d for p in pairs for r in (0, 1)):
            continue
        long0 = [d[(run, cp, p, 0)][1][50] for p in pairs]
        long1 = [d[(run, cp, p, 1)][1][50] for p in pairs]
        for k in KS:
            r0 = [d[(run, cp, p, 0)][1][k] for p in pairs]
            r1 = [d[(run, cp, p, 1)][1][k] for p in pairs]
            zero[(phase(cp), k)] += [x <= 1e-12 for x in r0 + r1]
            rep_tau[(phase(cp), k)].append(kendall(r0, r1))
            pred_tau[(phase(cp), k)].append((kendall(r0, long1) + kendall(r1, long0)) / 2)
    print(f"{'fase':20s} {'K':>3s} {'aval/dec':>8s} {'dec/exec':>8s} {'%zero':>6s} {'tau rep':>8s} {'tau vs 50':>9s}")
    for ph in PHASES:
        for k in KS:
            if (ph, k) in rep_tau:
                print(f"{ph:20s} {k:3d} {200 * k:8d} {5000 // k:8d} {100 * st.mean(zero[(ph, k)]):5.0f}% {st.mean(rep_tau[(ph, k)]):8.2f} {st.mean(pred_tau[(ph, k)]):9.2f}")


def stagnation_table(d, k=10):
    print(f"% de janelas de {k} gerações 'paradas' (dHV/HV < eps)")
    for ph in PHASES:
        cells = []
        for eps in (0, 1e-5, 3e-5, 5e-5, 1e-4, 1e-3):
            by_cp = defaultdict(list)
            for (run, cp, pair, rep), (h0, dk) in d.items():
                if phase(cp) == ph:
                    by_cp[cp].append(dk[k] <= 1e-12 if eps == 0 else dk[k] / h0 < eps)
            fractions = [100 * sum(v) / len(v) for v in by_cp.values()]
            if fractions:
                cells.append(f"eps={eps:g}: {min(fractions):.0f}-{max(fractions):.0f}%")
        if cells:
            print(f"  {ph:20s} " + " | ".join(cells))


def log_table(d, k=10, low=-8, high=-1):
    print(f"log10(dHV) numa janela de {k} gerações, piso 1e{low}, escalado de [{low}, {high}] para [0, 1]")
    for ph in PHASES:
        values, by_cp = [], defaultdict(list)
        for (run, cp, pair, rep), (h0, dk) in d.items():
            if phase(cp) == ph:
                v = math.log10(max(dk[k], 10 ** low))
                values.append(v)
                by_cp[cp].append(min(1, max(0, (v - low) / (high - low))))
        if not values:
            continue
        values.sort()
        n = len(values)
        spread = st.median([sorted(x)[int(.75 * len(x))] - sorted(x)[int(.25 * len(x))] for x in by_cp.values()])
        print(f"  {ph:20s} p1 {values[int(.01 * n)]:6.2f} | mediana {values[n // 2]:6.2f} | p99 {values[min(n - 1, int(.99 * n))]:6.2f} | spread {spread:.2f}")


def analyze(out, instances, instances_dir, wind):
    for inst in instances:
        data = load(out, inst)
        if not data:
            continue
        observed = extremes([front for *_, archive in data for front in archive.values()])
        old = deltas(data, observed, 1.1)
        new = deltas(data, d5_bounds(inst, instances_dir, float(wind)), 1.0)
        print(f"\n### {inst}: normalização pelos extremos observados (ref 1,1), como nas D3 e D16")
        k_table(old)
        stagnation_table(old)
        log_table(old)
        print(f"\n### {inst}: normalização da D5 (limites da instância, ref 1), como na recalibração da D4")
        stagnation_table(new)
        log_table(new)


def main():
    parser = base_parser("D3, D4 e D16: ganho de HV por janela de K gerações, a partir do mesmo estado, para cada par")
    parser.set_defaults(runs=2)
    parser.add_argument("--crossovers", nargs="+", default=["onepoint", "blockswap", "blockcopy"])
    parser.add_argument("--mutations", nargs="+", default=["random", "worst", "movement"])
    args = parser.parse_args()
    if not args.analyze_only:
        binary = prepare(args.out, args.instances_dir, with_budget(patch(args.crossovers, args.mutations), args.budget))
        jobs = [(args.out / "runs" / inst / str(r), [inst, args.angle, args.wind, "onepoint", "random"])
                for inst in args.instances for r in range(1, args.runs + 1)]
        run_jobs(args.out, binary, jobs, args.workers)
    analyze(args.out, args.instances, args.instances_dir, args.wind)


if __name__ == "__main__":
    main()
