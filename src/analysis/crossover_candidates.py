import csv
import statistics as st
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from common import area_under_curve, base_parser, hv_at, prepare, wilcoxon, wind_scenarios, with_budget

CROSSOVERS = ["onepoint", "blockswap", "uniform", "windstrip"]
MUTATIONS = ["random", "worst"]
CANDIDATES = ["uniform", "windstrip"]
CONFIGS = [(f"{c}+{m}", c, m) for m in MUTATIONS for c in CROSSOVERS]

FEASIBILITY_CHECK = """bool evaluate_and_register(Solution &solution){
  for(int z = 0; z < num_zones; z++){
    int occupied = 0;
    for(int p = 0; p < (int) solution.grid[z].size(); p++){
      if(solution.grid[z][p] != 0){
        occupied++;
      }
    }
    bool valid = occupied == turbines_per_zone[z] && (int) solution.turbines[z].size() == turbines_per_zone[z];
    for(const Turbine &t : solution.turbines[z]){
      if(t.zone != z || solution.grid[z][t.index] != t.id || t.x != foundations[z][t.index].x || t.y != foundations[z][t.index].y){
        valid = false;
      }
    }
    if(!valid){
      std::cerr << "INVALID LAYOUT in zone " << z << std::endl;
      exit(3);
    }
  }
"""


def patches(budget):
    evaluation = [
        ("#include <string>\n", "#include <string>\n#include <iostream>\n#include <cstdlib>\nextern std::vector<int> turbines_per_zone;\n"),
        ("bool evaluate_and_register(Solution &solution){\n", FEASIBILITY_CHECK),
    ]
    return with_budget({"src/global_modules/evaluation/evaluation.cpp": evaluation}, budget)


def run_all(out, binary, instance, runs, workers):
    winds = wind_scenarios()

    def job(item):
        (label, crossover, mutation), run = item
        folder = out / "runs" / instance / label / str(run)
        folder.mkdir(parents=True, exist_ok=True)
        angle, wind = winds[(instance, run)]
        start = time.time()
        with open(folder / "stdout.txt", "w") as log:
            code = subprocess.run([str(binary), instance, str(folder) + "/", angle, wind, crossover, mutation, str(run), "fixed"],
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
    print(f"\n######## {instance}: {len(runs)} execuções por par, orçamento {budget}")

    failed = [(label, r) for label in labels for r in runs if (base / label / str(r) / "time.txt").read_text().split()[1] != "0"]
    print(f"Execuções com erro (inclui layout inviável): {len(failed)} {failed[:5]}")

    rows = {(label, r): list(csv.DictReader(open(base / label / str(r) / "decisions.csv"))) for label in labels for r in runs if (label, r) not in failed}
    auc = {k: area_under_curve(v[:-1], budget) for k, v in rows.items()}
    hv = {(k, e): hv_at(v, e, budget) for k, v in rows.items() for e in (100000, budget)}
    hv.update({(k, 0): float(v[0]["hypervolume"]) for k, v in rows.items()})
    entry = {k: st.mean(float(x["entry_rate"]) for x in v[1:-1]) for k, v in rows.items()}

    print("\nPor par: AUC do HV até o orçamento, ganho de HV por fase, HV final e taxa de entrada no arquivo (médias)")
    print(f"  {'par':22s}{'AUC':>10s}{'ganho 0–100k':>14s}{'ganho 100k–fim':>16s}{'HV final':>10s}{'entrada':>9s}")
    for label in labels:
        keys = [(label, r) for r in runs if (label, r) in auc]
        print(f"  {label:22s}{st.mean(auc[k] for k in keys):10.5f}"
              f"{st.mean(hv[(k, 100000)] - hv[(k, 0)] for k in keys):14.5f}"
              f"{st.mean(hv[(k, budget)] - hv[(k, 100000)] for k in keys):16.5f}"
              f"{st.mean(hv[(k, budget)] for k in keys):10.5f}{st.mean(entry[k] for k in keys):9.4f}")

    print("\nCandidatos contra os crossovers atuais, com a mesma mutação: vitórias na AUC, diferença mediana e p de Wilcoxon pareado")
    for m in MUTATIONS:
        for cand in CANDIDATES:
            cells = []
            for ref in ("onepoint", "blockswap"):
                a, b = f"{cand}+{m}", f"{ref}+{m}"
                d = [auc[(a, r)] - auc[(b, r)] for r in runs if (a, r) in auc and (b, r) in auc]
                if d:
                    cells.append(f"× {ref}: {sum(x > 0 for x in d)}/{len(d)} ({st.median(d):+.5f}, p={wilcoxon(d):.2g})")
            print(f"  {cand}+{m:8s} " + " | ".join(cells))

    print("\nMelhor crossover de cada execução, por mutação (AUC)")
    for m in MUTATIONS:
        best = [max(CROSSOVERS, key=lambda c: auc.get((f"{c}+{m}", r), -1)) for r in runs]
        print(f"  {m:8s} " + ", ".join(f"{c} {best.count(c)}" for c in CROSSOVERS))


def main():
    sys.stdout.reconfigure(line_buffering=True)
    parser = base_parser("Crossovers candidatos (uniforme com genes comuns e faixa ao longo do vento) contra onepoint e blockswap")
    parser.set_defaults(instances=["A"], runs=20, budget=300000)
    args = parser.parse_args()
    if not args.analyze_only:
        binary = prepare(args.out, args.instances_dir, patches(args.budget))
        for inst in args.instances:
            run_all(args.out, binary, inst, args.runs, args.workers)
            analyze(args.out, inst, args.budget)
    else:
        for inst in args.instances:
            analyze(args.out, inst, args.budget)


if __name__ == "__main__":
    main()
