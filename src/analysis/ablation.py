import csv
import os
import statistics as st
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from common import REPO, area_under_curve, base_parser, hv_at, prepare, wilcoxon, wind_scenarios

CONFIGS = [
    ("1_sem_agente", "fixed", {}),
    ("1b_blockswap_worst", "fixed", {}),
    ("1w_windstrip_worst", "fixed", {}),
    ("2_aquecimento", "dqn", {"DAC_REWARD": "absolute"}),
    ("3_dual", "dual", {"DAC_REWARD": "absolute", "DAC_FIRST_ORDER": "fixed"}),
    ("2r_aquecimento", "dqn", {"DAC_REWARD": "rank"}),
    ("2r_aquecimento_5", "dqn", {"DAC_REWARD": "rank", "DAC_WARMUP": "0.05"}),
    ("3r_dual", "dual", {"DAC_REWARD": "rank", "DAC_FIRST_ORDER": "shuffled"}),
    ("4r_sem_mitigacao", "dqn", {"DAC_REWARD": "rank", "DAC_WARMUP": "0"}),
]
AGENT_VARIABLES = ("DAC_REWARD", "DAC_FIRST_ORDER", "DAC_WARMUP")
FIXED_PAIRS = {"1b_blockswap_worst": ("blockswap", "worst"), "1w_windstrip_worst": ("windstrip", "worst")}
COMPARISONS = [
    ("3_dual", "2_aquecimento"), ("2_aquecimento", "1_sem_agente"),
    ("2r_aquecimento", "2_aquecimento"), ("3r_dual", "3_dual"),
    ("3r_dual", "2r_aquecimento"), ("2r_aquecimento", "4r_sem_mitigacao"), ("3r_dual", "4r_sem_mitigacao"),
    ("3r_dual", "2r_aquecimento_5"), ("2r_aquecimento_5", "2r_aquecimento"), ("2r_aquecimento_5", "4r_sem_mitigacao"),
    ("3r_dual", "1_sem_agente"), ("3r_dual", "1b_blockswap_worst"), ("3r_dual", "1w_windstrip_worst"),
]
SNAPSHOTS = [50000, 100000, 150000, 200000, 250000, 300000, 500000, 1000000]
BUDGET = 1000000
COLD_START = 300000
PHASES = [("0–30%", 0, 300000), ("30–60%", 300000, 600000), ("60–100%", 600000, 10**7)]


def run_all(out, binary, instance, runs, workers, labels):
    winds = wind_scenarios()
    base_env = {k: v for k, v in os.environ.items() if k not in AGENT_VARIABLES}
    base_env.setdefault("DAC_AGENT_SCRIPT", str(REPO / "src" / "agent" / "agent.py"))

    def job(item):
        (label, controller, variables), run = item
        folder = out / "runs" / instance / label / str(run)
        folder.mkdir(parents=True, exist_ok=True)
        angle, wind = winds[(instance, run)]
        crossover, mutation = FIXED_PAIRS.get(label, ("onepoint", "random"))
        start = time.time()
        with open(folder / "stdout.txt", "w") as log:
            code = subprocess.run([str(binary), instance, str(folder) + "/", angle, wind, crossover, mutation, str(run), controller],
                                  cwd=out / "work", stdout=log, stderr=subprocess.STDOUT, env={**base_env, **variables}).returncode
        (folder / "time.txt").write_text(f"{time.time() - start:.1f}\n{code}\n")
        print(f"ok {instance} {label} {run} (código {code}, {time.time() - start:.0f} s)", flush=True)

    def finished(label, run):
        record = out / "runs" / instance / label / str(run) / "time.txt"
        return record.exists() and record.read_text().split()[1:2] == ["0"]

    items = [(config, run) for run in range(1, runs + 1) for config in CONFIGS if config[0] in labels and not finished(config[0], run)]
    print(f"{instance}: {len(items)} execuções a rodar (as já concluídas são mantidas)", flush=True)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(job, items))


def analyze(out, instance):
    base = out / "runs" / instance
    labels = [label for label, *_ in CONFIGS if (base / label).exists()]
    agents = [label for label, controller, _ in CONFIGS if label in labels and controller != "fixed"]
    runs = sorted({int(p.name) for label in labels for p in (base / label).iterdir()})
    print(f"\n######## {instance}: {len(runs)} execuções por configuração ({', '.join(labels)})")

    times = {label: [float((base / label / str(r) / "time.txt").read_text().split()[0]) for r in runs if (base / label / str(r) / "time.txt").exists()] for label in labels}
    print("\nTempo médio por execução: " + " | ".join(f"{label}: {st.mean(v) / 60:.1f} min" for label, v in times.items() if v))

    decisions = {}
    for label in labels:
        for r in runs:
            f = base / label / str(r) / "decisions.csv"
            if f.exists():
                decisions[(label, r)] = list(csv.DictReader(open(f)))
    auc = {k: area_under_curve(v[:-1], COLD_START) for k, v in decisions.items()}
    hv = {(label, r, e): hv_at(rows, e, BUDGET) for (label, r), rows in decisions.items() for e in SNAPSHOTS}

    print("\nHV com os limites da instância (D6, ref 1), média ± desvio")
    print(f"  {'avaliações':>10s} " + "".join(f"{label:>20s}" for label in labels))
    for e in SNAPSHOTS:
        cells = []
        for label in labels:
            values = [hv[(label, r, e)] for r in runs if (label, r, e) in hv]
            cells.append(f"{st.mean(values):.4f} ± {st.stdev(values):.4f}" if len(values) > 1 else "—")
        print(f"  {e:>10d} " + "".join(f"{c:>20s}" for c in cells))
    print(f"  {'AUC 0–30%':>10s} " + "".join(f"{st.mean(auc[(label, r)] for r in runs if (label, r) in auc):>20.5f}" for label in labels))

    print("\nComparações pareadas (mesma semente e vento): vitórias da primeira, diferença mediana e p de Wilcoxon")
    print("  Métrica principal: AUC do HV até 30% do orçamento; secundárias: HV com 300 mil e 1 milhão (todos com os limites da instância, D6)")
    for a, b in COMPARISONS:
        if a not in labels or b not in labels:
            continue
        cells = []
        d = [auc[(a, r)] - auc[(b, r)] for r in runs if (a, r) in auc and (b, r) in auc]
        cells.append(f"AUC 0–30% {sum(x > 0 for x in d)}/{len(d)} ({st.median(d):+.5f}, p={wilcoxon(d):.2g})")
        for e in (COLD_START, BUDGET):
            d = [hv[(a, r, e)] - hv[(b, r, e)] for r in runs if (a, r, e) in hv and (b, r, e) in hv]
            cells.append(f"HV {e // 1000}k {sum(x > 0 for x in d)}/{len(d)} ({st.median(d):+.4f}, p={wilcoxon(d):.2g})")
        print(f"  {a} > {b}: " + " | ".join(cells))

    print("\nHV do decisions.csv (limites da D5) no início da busca, média entre as execuções")
    grid = [10000, 25000, 50000, 75000, 100000, 150000, 200000, 300000]
    print(f"  {'avaliações':>10s} " + "".join(f"{label:>18s}" for label in labels))
    for g in grid:
        cells = []
        for label in labels:
            values = []
            for r in runs:
                rows = [x for x in decisions.get((label, r), []) if int(x["evaluations"]) <= g]
                if rows:
                    values.append(float(rows[-1]["hypervolume"]))
            cells.append(f"{st.mean(values):.4f}" if values else "—")
        print(f"  {g:>10d} " + "".join(f"{c:>18s}" for c in cells))

    print("\nQuem decidiu, por fase do orçamento (soma das execuções)")
    for label in agents:
        for name, lo, hi in PHASES:
            counter = Counter(x["decided_by"] for r in runs for x in decisions.get((label, r), [])[:-1] if lo <= int(x["evaluations"]) < hi)
            print(f"  {label:16s} {name:8s} {dict(counter)}")

    print("\nPares escolhidos, por fase (fração das decisões); o ponto 3 indicou worst > random > movement no início")
    for label in agents:
        for name, lo, hi in PHASES:
            rows = [x for r in runs for x in decisions.get((label, r), [])[:-1] if lo <= int(x["evaluations"]) < hi]
            counter = Counter(f"{x['crossover']}+{x['mutation']}" for x in rows)
            mutations = Counter(x["mutation"] for x in rows)
            total = sum(counter.values()) or 1
            print(f"  {label:16s} {name:8s} worst {mutations['worst'] / total:.0%}, movement {mutations['movement'] / total:.0%} | "
                  + ", ".join(f"{k} {v / total:.0%}" for k, v in counter.most_common()))

    print("\nEstagnação: fração das decisões com o contador > 0, por fase")
    for label in labels:
        cells = []
        for name, lo, hi in PHASES:
            rows = [x for r in runs for x in decisions.get((label, r), []) if lo <= int(x["evaluations"]) < hi]
            if rows:
                cells.append(f"{name}: {sum(int(x['stagnation_count']) > 0 for x in rows) / len(rows):.0%}")
        print(f"  {label:16s} " + " | ".join(cells))


def main():
    sys.stdout.reconfigure(line_buffering=True)
    parser = base_parser("Fase 5: as configurações da ablação nas instâncias de desenvolvimento, com o vento do CEC 2026")
    parser.set_defaults(instances=["A"], runs=20)
    parser.add_argument("--configs", nargs="+", default=[label for label, *_ in CONFIGS], choices=[label for label, *_ in CONFIGS])
    args = parser.parse_args()
    if not args.analyze_only:
        binary = prepare(args.out, args.instances_dir, {})
        for inst in args.instances:
            run_all(args.out, binary, inst, args.runs, args.workers, args.configs)
            analyze(args.out, inst)
    else:
        for inst in args.instances:
            analyze(args.out, inst)


if __name__ == "__main__":
    main()
