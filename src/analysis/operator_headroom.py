import csv
import statistics as st
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

from common import area_under_curve, base_parser, hv_at, prepare, wind_scenarios, with_budget

PAIRS = [(c, m) for c in ("onepoint", "blockswap", "windstrip") for m in ("random", "worst", "movement")]
CONFIGS = [(f"{c}+{m}", c, m, "fixed") for c, m in PAIRS] + [("random", "onepoint", "random", "random")]


def run_all(out, binary, instance, runs, workers):
    winds = wind_scenarios()

    def job(item):
        (label, crossover, mutation, controller), run = item
        folder = out / "runs" / instance / label / str(run)
        folder.mkdir(parents=True, exist_ok=True)
        angle, wind = winds[(instance, run)]
        start = time.time()
        with open(folder / "stdout.txt", "w") as log:
            code = subprocess.run([str(binary), instance, str(folder) + "/", angle, wind, crossover, mutation, str(run), controller],
                                  cwd=out / "work", stdout=log, stderr=subprocess.STDOUT).returncode
        (folder / "time.txt").write_text(f"{time.time() - start:.1f}\n{code}\n")
        print(f"ok {instance} {label} {run} (código {code}, {time.time() - start:.0f} s)", flush=True)

    items = [(config, run) for run in range(1, runs + 1) for config in CONFIGS]
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(job, items))


def analyze(out, instance, budget):
    base = out / "runs" / instance
    labels = [label for label, *_ in CONFIGS if (base / label).exists()]
    runs = sorted({int(p.name) for label in labels for p in (base / label).iterdir()})
    snapshots = [e for e in range(50000, budget + 1, 50000)]
    print(f"\n######## {instance}: {len(runs)} execuções por configuração, orçamento {budget}", flush=True)

    hv, auc = {}, {}
    for r in runs:
        for label in labels:
            rows = list(csv.DictReader(open(base / label / str(r) / "decisions.csv")))
            auc[(label, r)] = area_under_curve(rows[:-1], budget)
            for e in snapshots:
                hv[(label, r, e)] = hv_at(rows, e, budget)

    print("\nHV com os limites da instância (D6, ref 1), média")
    print(f"  {'configuração':20s}" + "".join(f"{e // 1000:>8d}k" for e in snapshots) + f"{'AUC':>12s}{'posto':>8s}")
    ranks = {label: [] for label in labels}
    for r in runs:
        ordered = sorted(labels, key=lambda label: -auc[(label, r)])
        for position, label in enumerate(ordered, 1):
            ranks[label].append(position)
    for label in sorted(labels, key=lambda label: st.mean(ranks[label])):
        print(f"  {label:20s}" + "".join(f"{st.mean(hv[(label, r, e)] for r in runs):9.4f}" for e in snapshots)
              + f"{st.mean(auc[(label, r)] for r in runs):12.5f}{st.mean(ranks[label]):8.2f}")

    print("\nCada par fixo contra o random, pareado por execução: vitórias e diferença mediana")
    for label in labels:
        if label == "random":
            continue
        cells = []
        for e in (snapshots[0], snapshots[len(snapshots) // 2], snapshots[-1]):
            d = [hv[(label, r, e)] - hv[("random", r, e)] for r in runs]
            cells.append(f"HV {e // 1000}k {sum(x > 0 for x in d)}/{len(d)} ({st.median(d):+.4f})")
        d = [auc[(label, r)] - auc[("random", r)] for r in runs]
        cells.append(f"AUC {sum(x > 0 for x in d)}/{len(d)} ({st.median(d):+.5f})")
        print(f"  {label:20s} " + " | ".join(cells))

    best = max((label for label in labels if label != "random"), key=lambda label: st.mean(auc[(label, r)] for r in runs))
    oracle = [max(auc[(label, r)] for label in labels if label != "random") - auc[("random", r)] for r in runs]
    print(f"\nMelhor par fixo pela AUC média: {best}")
    print(f"Folga do oráculo (melhor par de cada execução − random, na AUC): mediana {st.median(oracle):+.5f}, mínimo {min(oracle):+.5f}")


def main():
    parser = base_parser("Ponto 3: há o que aprender no início da busca? Os 9 pares fixos contra o sorteio uniforme")
    parser.set_defaults(instances=["A", "240"], runs=20, budget=300000)
    args = parser.parse_args()
    if not args.analyze_only:
        binary = prepare(args.out, args.instances_dir, with_budget({}, args.budget))
        for inst in args.instances:
            run_all(args.out, binary, inst, args.runs, args.workers)
            analyze(args.out, inst, args.budget)
    else:
        for inst in args.instances:
            analyze(args.out, inst, args.budget)


if __name__ == "__main__":
    main()
