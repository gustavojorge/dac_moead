import math
import statistics as st
from collections import defaultdict

import numpy as np

from common import base_parser, d5_bounds, hv_2d, prepare, run_jobs, with_budget

EPS, TS = 5e-5, 20
PHASES = [("início (≤50 mil)", 0, 50000), ("meio (100–400 mil)", 100000, 400000), ("fim (≥500 mil)", 500000, 10**7)]
FEATURES = ["f1_fe", "f2_stag", "f3_logdhv", "f4_spacing", "entry_rate", "std5_log", "std5_cv"]
BASE = ["f1_fe", "f2_stag", "f3_logdhv", "f4_spacing"]
PAIRS = [(cx, mu) for cx in ("onepoint", "blockswap") for mu in ("random", "worst", "movement")]

PATCH = {
    "src/global_modules/evaluation/evaluation.cpp": [
        ("#include <string>\n", "#include <string>\n#include <fstream>\n"),
        ("  bool accepted = pareto->adicionarSol(sol);\n",
         "  bool accepted = pareto->adicionarSol(sol);\n  static long long window_accepted = 0;\n  if(accepted) window_accepted++;\n"),
        ("  countRevalue++;\n", """  countRevalue++;

  if(countRevalue % 2000 == 0){
    pareto->printAllSolutions(root_folder + "archive_" + to_string(countRevalue) + ".txt");
    ofstream entries(root_folder + "entries.txt", ios::app);
    entries << countRevalue << " " << window_accepted << "\\n";
    window_accepted = 0;
  }
"""),
    ],
    "src/metaheuristics/moead/moead.cpp": [
        ("#include <random>\n", "#include <random>\n#include <fstream>\n"),
        ("  int last_decision = countRevalue;\n", "  int last_decision = countRevalue;\n  int next_dump = 0;\n"),
        ('    infoRun << "Generation "', """    if (countRevalue >= next_dump) {
      ofstream pd(root_folder + "population_" + to_string(next_dump) + ".txt");
      for (auto &s : population) { for (auto &zt : s.turbines) for (auto &t : zt) pd << t.zone << " " << t.x << " " << t.y << " "; pd << "\\n"; }
      next_dump += 50000;
    }

    infoRun << "Generation \""""),
    ],
}


def load_population(path):
    return [np.array(line.split(), dtype=float).reshape(-1, 3) for line in open(path) if line.strip()]


def geographic(x, y):
    sides = []
    for a, b in ((x, y), (y, x)):
        nearest = []
        for zone in np.unique(a[:, 0]):
            pa, pb = a[a[:, 0] == zone][:, 1:], b[b[:, 0] == zone][:, 1:]
            nearest.append(np.sqrt(((pa[:, None, :] - pb[None, :, :]) ** 2).sum(-1)).min(1))
        sides.append(np.concatenate(nearest).mean())
    return (sides[0] + sides[1]) / 2


def hamming(x, y):
    sx, sy = {tuple(r) for r in x}, {tuple(r) for r in y}
    return 1 - len(sx & sy) / len(sx)


def diversity_table(out, inst):
    print(f"\n### {inst}: diversidade da população (média sobre todos os pares de layouts)")
    for label in sorted((out / "runs" / inst).iterdir()):
        if label.name.startswith("controller"):
            continue
        folder = sorted(label.iterdir())[0]
        files = sorted(folder.glob("population_*.txt"), key=lambda f: int(f.stem.split("_")[1]))
        if not files:
            continue
        cells = []
        for f in files[::4]:
            pop = load_population(f)
            pairs = [(i, j) for i in range(len(pop)) for j in range(i + 1, len(pop))]
            geo = np.mean([geographic(pop[i], pop[j]) for i, j in pairs])
            ham = np.mean([hamming(pop[i], pop[j]) for i, j in pairs])
            cells.append(f"{int(f.stem.split('_')[1]) // 1000}k: {geo:.0f} m / {ham:.2f}")
        print(f"  {label.name:20s} " + " | ".join(cells))


def spacing_feature(q):
    if len(q) < 3:
        return 0.0
    a = np.array(q)
    d = np.abs(a[:, None, :] - a[None, :, :]).sum(-1)
    np.fill_diagonal(d, np.inf)
    nn = d.min(1)
    m = nn.mean()
    c = math.sqrt(((m - nn) ** 2).sum() / (len(nn) - 1)) / m if m > 0 else 0.0
    return c / (1 + c)


def series(folder, bounds):
    cmin, cmax, pmin, pmax = bounds
    entries = {int(e): int(n) for e, n in (line.split() for line in open(folder / "entries.txt"))}
    rows, previous, v, deltas = [], None, 0, []
    for e in sorted(entries):
        pts = [tuple(map(float, line.split()[:2])) for line in open(folder / f"archive_{e}.txt") if line.strip()]
        hv = hv_2d(pts, cmin, cmax, pmin, pmax, 1.0)
        if previous is None:
            previous = hv
            continue
        dhv = hv - previous
        v = v + 1 if dhv / max(hv, 1e-12) < EPS else 0
        deltas.append(dhv)
        last = deltas[-5:]
        std5 = st.pstdev(last) if len(last) >= 2 else 0.0
        mean5 = st.mean(abs(x) for x in last)
        cv = std5 / mean5 if mean5 > 0 else 0.0
        q = [((c - cmin) / (cmax - cmin), (p - pmin) / (pmax - pmin)) for c, p in pts]
        rows.append({
            "evals": e, "dhv": dhv,
            "f1_fe": e / 1e6,
            "f2_stag": min(v / TS, 1.0),
            "f3_logdhv": min(1, max(0, (math.log10(max(dhv, 1e-8)) + 8) / 7)),
            "f4_spacing": spacing_feature(q),
            "entry_rate": entries[e] / 2000,
            "std5_log": min(1, max(0, (math.log10(max(std5, 1e-8)) + 8) / 7)),
            "std5_cv": cv / (1 + cv),
        })
        previous = hv
    return rows


def spearman(a, b):
    return float(np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1])


def r2(x, y):
    x = np.column_stack([np.ones(len(y)), x])
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    return 1 - (y - x @ beta).var() / y.var()


def feature_tables(out, inst, instances_dir, wind):
    bounds = d5_bounds(inst, instances_dir, float(wind))
    data = defaultdict(list)
    for entries in sorted((out / "runs" / inst).glob("*/*/entries.txt")):
        data[entries.parent.parent.name].append(series(entries.parent, bounds))
    print(f"\n### {inst}: features por janela de 2.000 avaliações ({sum(len(v) for v in data.values())} execuções)")
    print("\n1) mediana [p10–p90] por fase")
    for f in FEATURES:
        cells = []
        for name, lo, hi in PHASES:
            vals = sorted(r[f] for runs in data.values() for rows in runs for r in rows if lo <= r["evals"] <= hi)
            n = len(vals)
            if n:
                cells.append(f"{name}: {vals[n // 2]:.3f} [{vals[n // 10]:.3f}–{vals[9 * n // 10]:.3f}]")
        print(f"  {f:11s} " + " | ".join(cells))
    print("\n2) eta² entre os pares fixos, por fase (0 = não distingue, 1 = distingue totalmente)")
    fixed = {k: v for k, v in data.items() if not k.startswith("controller")}
    for f in FEATURES:
        cells = []
        for name, lo, hi in PHASES:
            groups = [[r[f] for rows in runs for r in rows if lo <= r["evals"] <= hi] for runs in fixed.values()]
            groups = [g for g in groups if g]
            values = [x for g in groups for x in g]
            if not values:
                continue
            grand = st.mean(values)
            total = sum((x - grand) ** 2 for x in values)
            between = sum(len(g) * (st.mean(g) - grand) ** 2 for g in groups)
            cells.append(f"{name}: {between / total if total else 0:.2f}")
        print(f"  {f:11s} " + " | ".join(cells))
    print("\n3) correlação de Spearman (janelas a partir de 50 mil)")
    pooled = [r for runs in data.values() for rows in runs for r in rows if r["evals"] >= 50000]
    cols = {f: np.array([r[f] for r in pooled]) for f in FEATURES}
    print("  " + " " * 11 + "".join(f"{f[:10]:>11s}" for f in FEATURES))
    for f in FEATURES:
        print(f"  {f:11s}" + "".join(f"{spearman(cols[f], cols[g]):11.2f}" for g in FEATURES))
    print("\n4) R² da regressão do log10 dHV da janela seguinte")
    x, y = defaultdict(list), []
    for rows in (rows for runs in data.values() for rows in runs):
        for a, b in zip(rows, rows[1:]):
            if a["evals"] >= 50000:
                for f in FEATURES:
                    x[f].append(a[f])
                y.append(math.log10(max(b["dhv"], 1e-8)))
    y = np.array(y)
    if len(y) < 10:
        return
    for label, feats in [("4 features (D4 sem a diversidade)", BASE), ("+ entry_rate", BASE + ["entry_rate"]),
                         ("+ std5_log", BASE + ["std5_log"]), ("+ std5_cv", BASE + ["std5_cv"]),
                         ("+ entry_rate + std5_log", BASE + ["entry_rate", "std5_log"])]:
        print(f"  {label:34s} R² = {r2(np.column_stack([x[f] for f in feats]), y):.3f}")


def main():
    parser = base_parser("D22: diversidade dos layouts e candidatas a feature 5 (taxa de entrada no arquivo, desvio do ΔHV)")
    parser.set_defaults(runs=1)
    parser.add_argument("--random-seeds", nargs="+", default=["1", "2"], help="sementes das execuções com o controlador random")
    args = parser.parse_args()
    if not args.analyze_only:
        binary = prepare(args.out, args.instances_dir, with_budget(PATCH, args.budget))
        jobs = []
        for inst in args.instances:
            for cx, mu in PAIRS:
                for r in range(1, args.runs + 1):
                    jobs.append((args.out / "runs" / inst / f"{cx}_{mu}" / str(r), [inst, args.angle, args.wind, cx, mu, str(r), "fixed"]))
            for seed in args.random_seeds:
                jobs.append((args.out / "runs" / inst / "controller_random" / seed, [inst, args.angle, args.wind, "onepoint", "random", seed, "random"]))
        run_jobs(args.out, binary, jobs, args.workers)
    for inst in args.instances:
        diversity_table(args.out, inst)
        feature_tables(args.out, inst, args.instances_dir, args.wind)


if __name__ == "__main__":
    main()
