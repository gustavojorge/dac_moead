import csv
import math

import numpy as np

from common import base_parser, curve_power, hv_2d, prepare, read_front, run_jobs, site_dir, turbines_per_zone, with_budget

EPS, TS, LOG_FLOOR, LOG_CEILING = 5e-5, 20, -8.0, -1.0
TOLERANCE = {"hypervolume": 1e-9, "reward": 1e-9, "fe": 1e-12, "stagnation": 1e-12, "log_dhv": 1e-6, "spacing": 1e-9}

DUMP = '        pareto->printAllSolutions(root_folder + "decision_archive_" + to_string(decision) + ".txt");\n'
PATCH = {
    "src/metaheuristics/moead/moead.cpp": [
        ("  SearchState state = search_state_measure(true);\n",
         "  SearchState state = search_state_measure(true);\n" + DUMP.replace("        ", "  ", 1)),
        ("      state = search_state_measure(false);\n",
         "      state = search_state_measure(false);\n" + DUMP.replace("        ", "      ", 1)),
        ("  state = search_state_measure(false);\n  log_decision(decisions, decision, state, \"-\", \"-\");\n",
         "  state = search_state_measure(false);\n" + DUMP.replace("        ", "  ", 1) + "  log_decision(decisions, decision, state, \"-\", \"-\");\n"),
    ],
}


def f32(x):
    return float(np.float32(x))


def bounds(instance, instances_dir, wind):
    folder = site_dir(instances_dir) / instance
    zones = {}
    for line in open(folder / "availablePositions.txt"):
        parts = line.split()
        if parts:
            zones.setdefault(int(float(parts[4])), []).append(float(parts[3]))
    quota = turbines_per_zone(instance, instances_dir)
    ids = sorted(zones)[:len(quota)]
    cost_min = sum(sum(sorted(zones[z])[:n]) for z, n in zip(ids, quota))
    cost_max = sum(sum(sorted(zones[z])[-n:]) for z, n in zip(ids, quota))
    w = f32(wind)
    cube = w * w * w
    mobile_power = f32(curve_power(instances_dir / "wtg" / "NREL-15-240.txt", w))
    fixed_power = f32(curve_power(instances_dir / "wtg" / "NREL-10-179.txt", w, previous_default=0.0))
    fixed = sum(1 for line in open(folder / "fixed_wf.txt") if line.strip())
    power_max = 0.6127 * cube * sum(quota) * mobile_power + fixed * (0.6127 * cube * fixed_power)
    return cost_min, cost_max, 0.0, power_max


def spacing(points, b):
    cost_min, cost_max, _, power_max = b
    q = np.array([((c - cost_min) / (cost_max - cost_min), (power_max - p) / power_max) for c, p in points])
    if len(q) < 3:
        return 0.0
    d = np.abs(q[:, None, :] - q[None, :, :]).sum(-1)
    np.fill_diagonal(d, np.inf)
    nearest = d.min(1)
    mean = nearest.mean()
    ratio = math.sqrt(((mean - nearest) ** 2).sum() / (len(nearest) - 1)) / mean
    return ratio / (1 + ratio)


def check(folder, b, budget):
    rows = list(csv.DictReader(open(folder / "decisions.csv")))
    worst = {k: 0.0 for k in TOLERANCE}
    failures, previous_hv, previous_evals, counter = [], None, 0, 0
    for row in rows:
        k = int(row["decision"])
        points = read_front(folder / f"decision_archive_{k}.txt")
        hv = hv_2d(points, *b, ref=1.0)
        reward = 0.0 if previous_hv is None else hv - previous_hv
        if previous_hv is not None:
            counter = counter + 1 if reward / max(hv, 1e-12) < EPS else 0
        log_dhv = min(1, max(0, (math.log10(max(reward, 10 ** LOG_FLOOR)) - LOG_FLOOR) / (LOG_CEILING - LOG_FLOOR)))
        expected = {
            "hypervolume": hv, "reward": reward, "fe": int(row["evaluations"]) / budget,
            "stagnation": min(counter / TS, 1.0), "log_dhv": log_dhv, "spacing": spacing(points, b),
        }
        for key, value in expected.items():
            diff = abs(float(row[key]) - value)
            worst[key] = max(worst[key], diff)
            if diff > TOLERANCE[key]:
                failures.append(f"decisão {k}, {key}: C++ {row[key]} | Python {value:.12g}")
        if int(row["stagnation_count"]) != counter:
            failures.append(f"decisão {k}, stagnation_count: C++ {row['stagnation_count']} | Python {counter}")
        window = int(row["evaluations"]) - previous_evals
        accepted = float(row["entry_rate"]) * window
        if not (0 <= float(row["entry_rate"]) <= 1) or abs(accepted - round(accepted)) > 1e-6:
            failures.append(f"decisão {k}, entry_rate {row['entry_rate']} incompatível com a janela de {window} avaliações")
        previous_hv, previous_evals = hv, int(row["evaluations"])
    return len(rows), worst, failures


def main():
    parser = base_parser("Fase 2: confere o decisions.csv do C++ contra um recálculo independente em Python")
    parser.set_defaults(runs=1, budget=200000)
    parser.add_argument("--pairs", nargs="+", default=["onepoint:random", "blockswap:worst"])
    parser.add_argument("--controllers", nargs="+", default=["fixed", "random"])
    args = parser.parse_args()
    if not args.analyze_only:
        binary = prepare(args.out, args.instances_dir, with_budget(PATCH, args.budget))
        jobs = [(args.out / "runs" / inst / f"{pair.replace(':', '_')}_{ctl}" / str(r), [inst, args.angle, args.wind, *pair.split(":"), str(r), ctl])
                for inst in args.instances for pair in args.pairs for ctl in args.controllers for r in range(1, args.runs + 1)]
        run_jobs(args.out, binary, jobs, args.workers)
    ok = True
    for inst in args.instances:
        b = bounds(inst, args.instances_dir, float(args.wind))
        for folder in sorted((args.out / "runs" / inst).glob("*/*")):
            n, worst, failures = check(folder, b, args.budget)
            status = "OK" if not failures else f"{len(failures)} divergências"
            print(f"{inst} {folder.parent.name}/{folder.name}: {n} decisões, {status} | maior diferença: " +
                  ", ".join(f"{k} {v:.1e}" for k, v in worst.items()))
            for f in failures[:5]:
                print("   ", f)
            ok = ok and not failures
    print("\nResultado:", "todas as decisões conferem" if ok else "há divergências")


if __name__ == "__main__":
    main()
