import csv
import statistics as st
from collections import defaultdict

from common import CROSSOVERS, MUTATIONS, base_parser, extremes, hv_2d, prepare, read_front, run_jobs, with_budget

BANDS, STAGES = 5, 4
CASES = ["copia", "so_mutacao", "so_crossover", "ambos"]

PATCH = {
    "src/metaheuristics/moead/moead.cpp": [
        ("#include <random>\n", "#include <random>\n#include <fstream>\n"),
        ("  while (countRevalue < stop_criteria) {\n",
         "  static long long probe[5][4][4][4] = {};\n\n  while (countRevalue < stop_criteria) {\n"),
        ("      //CROSSOVER\n", "      bool did_cross = false, did_mut = false;\n      //CROSSOVER\n"),
        ("        *child2 = apply_crossover(action.first, *parentB, *parentA);\n      }\n",
         "        *child2 = apply_crossover(action.first, *parentB, *parentA);\n        did_cross = true;\n      }\n"),
        ("      if((static_cast<double>(rand()) / RAND_MAX) < input_mutation_prob){\n",
         "      if((static_cast<double>(rand()) / RAND_MAX) < input_mutation_prob){\n        did_mut = true;\n"),
        ("      // Step 2.4: Neighboring solutions update\n",
         """      {
        int band = min(4, (int) (lambda_vector[i].first * 5));
        int stage = min(3, (int) (4.0 * countRevalue / stop_criteria));
        int kase = (did_cross ? 2 : 0) + (did_mut ? 1 : 0);
        probe[band][stage][kase][0]++;
        for (Solution *ch : {child1, child2}) {
          int wins = 0;
          for (int j : neighborhood[i]) {
            if (calculate_gte(ch->fitness, lambda_vector[j], z_point) < calculate_gte(population[j].fitness, lambda_vector[j], z_point)) wins++;
          }
          probe[band][stage][kase][1]++;
          if (wins > 0) probe[band][stage][kase][2]++;
          probe[band][stage][kase][3] += wins;
        }
      }

      // Step 2.4: Neighboring solutions update
"""),
        ("  infoRun.close();\n",
         """  infoRun.close();
  ofstream pr(root_folder + "aos_probe.csv");
  pr << "crossover,mutation,band,stage,case,decisions,children,winners,wins\\n";
  for (int b = 0; b < 5; b++) for (int s = 0; s < 4; s++) for (int c = 0; c < 4; c++)
    pr << crossover_type << "," << mutation_type << "," << b << "," << s << "," << c << "," << probe[b][s][c][0] << "," << probe[b][s][c][1] << "," << probe[b][s][c][2] << "," << probe[b][s][c][3] << "\\n";
"""),
    ],
}


def analyze(out, instances, budget):
    for inst in instances:
        rows = []
        for f in out.glob(f"runs/{inst}/*/*/aos_probe.csv"):
            rows += list(csv.DictReader(open(f)))
        if not rows:
            continue
        print(f"\n### {inst}: taxa de sucesso (filho vence >= 1 vizinho de B(i) no g_te)")
        for label, case, key in (("crossover", "2", "crossover"), ("mutação", "1", "mutation")):
            print(f"\n{label} (só esse operador aplicado), por faixa de lambda_i1 (0 = foco em potência) e quartil do orçamento")
            table = defaultdict(lambda: [0, 0])
            for r in rows:
                if r["case"] == case:
                    t = table[(r[key], r["band"], r["stage"])]
                    t[0] += int(r["winners"])
                    t[1] += int(r["children"])
            operators = sorted({k[0] for k in table})
            for stage in range(STAGES):
                print(f"  Q{stage + 1}: " + " | ".join(
                    f"faixa {b}: " + " ".join(f"{op}={100 * table[(op, str(b), str(stage))][0] / max(1, table[(op, str(b), str(stage))][1]):.2f}%" for op in operators)
                    for b in range(BANDS)))
        copies = defaultdict(lambda: [0, 0])
        for r in rows:
            c = copies[r["stage"]]
            c[1] += int(r["decisions"])
            if r["case"] == "0":
                c[0] += int(r["decisions"])
        print("\ndecisões sem operador (cópias), por quartil: " + " ".join(f"Q{int(s) + 1}={100 * v[0] / v[1]:.1f}%" for s, v in sorted(copies.items())))

        fronts = {}
        for f in out.glob(f"runs/{inst}/*/*/{inst}_moead_{budget}.txt"):
            fronts[f] = read_front(f)
        bounds = extremes(fronts.values())
        by_pair = defaultdict(list)
        for f, front in fronts.items():
            by_pair[f.parent.parent.name].append(hv_2d(front, *bounds, ref=1.1))
        print(f"\nHV final (extremos de todas as frentes da instância, ponto de referência 1,1)")
        for pair, values in sorted(by_pair.items(), key=lambda kv: -st.mean(kv[1])):
            sd = st.stdev(values) if len(values) > 1 else 0.0
            print(f"  {pair:20s} {st.mean(values):.4f} ± {sd:.4f}  n={len(values)}")


def main():
    parser = base_parser("D1: sucesso por operador, faixa de lambda e fase da busca, e HV final dos 9 pares fixos")
    parser.add_argument("--crossovers", nargs="+", default=CROSSOVERS)
    parser.add_argument("--mutations", nargs="+", default=MUTATIONS)
    args = parser.parse_args()
    if not args.analyze_only:
        binary = prepare(args.out, args.instances_dir, with_budget(PATCH, args.budget))
        jobs = [(args.out / "runs" / inst / f"{cx}_{mu}" / str(r), [inst, args.angle, args.wind, cx, mu])
                for inst in args.instances for cx in args.crossovers for mu in args.mutations for r in range(1, args.runs + 1)]
        run_jobs(args.out, binary, jobs, args.workers)
    analyze(args.out, args.instances, args.budget)


if __name__ == "__main__":
    main()
