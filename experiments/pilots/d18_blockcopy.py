import csv
import statistics as st
from collections import defaultdict

from common import base_parser, extremes, hv_2d, prepare, read_front, run_jobs, with_budget

BLOCKCOPY = "src/global_modules/genetic_operators/crossover/block_copy_crossover.cpp"
MOEAD = "src/metaheuristics/moead/moead.cpp"

COUNTERS = [
    ("#include <vector>\n", "#include <vector>\n#include <fstream>\n#include <cstdlib>\n"),
    ("static vector<double> lattice_min_x, lattice_min_y, lattice_step_x, lattice_step_y;\n",
     """static vector<double> lattice_min_x, lattice_min_y, lattice_step_x, lattice_step_y;
static long long bc_calls = 0, bc_ident = 0, bc_req = 0, bc_changed = 0, bc_pasted = 0, bc_trim = 0, bc_fill = 0, bc_dom = 0, bc_domd = 0, bc_nd = 0;
static void bc_dump(){
  ofstream o(root_folder + "bc_probe.csv");
  o << "calls,identical,required,changed,pasted,trimmed,fillers,child_dom_base,base_dom_child,nondominated\\n";
  o << bc_calls << "," << bc_ident << "," << bc_req << "," << bc_changed << "," << bc_pasted << "," << bc_trim << "," << bc_fill << "," << bc_dom << "," << bc_domd << "," << bc_nd << "\\n";
}
"""),
    ("  lattice.assign(num_zones, {});", "  atexit(bc_dump);\n  lattice.assign(num_zones, {});"),
    ("  int required = base_solution.turbines[zone].size();\n", "  int required = base_solution.turbines[zone].size();\n  bc_pasted += pasted.size();\n"),
    ("    kept_base.erase(kept_base.begin() + removed);\n  }", "    kept_base.erase(kept_base.begin() + removed);\n    bc_trim++;\n  }"),
    ("      kept_base.push_back(filler);\n    }", "      kept_base.push_back(filler);\n      bc_fill++;\n    }"),
    ("""  if(same_layout(offspring_solution, base_solution)){
    return base_solution;
  }
""", """  bc_calls++;
  for(int z = 0; z < num_zones; z++){
    bc_req += base_solution.turbines[z].size();
    for(int p = 0; p < (int) base_solution.grid[z].size(); p++){
      if(base_solution.grid[z][p] != 0 && offspring_solution.grid[z][p] == 0) bc_changed++;
    }
  }
  if(same_layout(offspring_solution, base_solution) || same_layout(offspring_solution, donor_solution)){
    bc_ident++;
  }
  if(same_layout(offspring_solution, base_solution)){
    return base_solution;
  }
"""),
    ("""  calculate_cost(offspring_solution);
  calculate_power(offspring_solution);
""", """  calculate_cost(offspring_solution);
  calculate_power(offspring_solution);
  {
    double c1 = offspring_solution.fitness.first, p1 = offspring_solution.fitness.second;
    double c0 = base_solution.fitness.first, p0 = base_solution.fitness.second;
    if(c1 >= c0 && p1 >= p0 && (c1 > c0 || p1 > p0)) bc_dom++;
    else if(c0 >= c1 && p0 >= p1) bc_domd++;
    else bc_nd++;
  }
"""),
]

REDESIGN = [
    ("""  int target;
  do{
    target = rand() % zone_foundations.size();
  } while(target == center.index);""", """  vector<int> base_foundations;
  for(const Turbine &t : base_solution.turbines[zone]){
    if(t.index != center.index){
      base_foundations.push_back(t.index);
    }
  }
  int target = base_foundations.empty() ? center.index : base_foundations[rand() % base_foundations.size()];"""),
]

SUCCESS = [
    ("#include <random>\n", "#include <random>\n#include <fstream>\n"),
    ("  while (countRevalue < stop_criteria) {\n", "  long long sc_children = 0, sc_success = 0;\n\n  while (countRevalue < stop_criteria) {\n"),
    ("      //CROSSOVER\n", "      bool did_cross = false, did_mut = false;\n      //CROSSOVER\n"),
    ("        *child2 = crossover_operator(*parentB, *parentA);\n      }\n",
     "        *child2 = crossover_operator(*parentB, *parentA);\n        did_cross = true;\n      }\n"),
    ("      if((static_cast<double>(rand()) / RAND_MAX) < input_mutation_prob){\n",
     "      if((static_cast<double>(rand()) / RAND_MAX) < input_mutation_prob){\n        did_mut = true;\n"),
    ("      // Step 2.4: Neighboring solutions update\n", """      if (did_cross && !did_mut) {
        for (Solution *ch : {child1, child2}) {
          bool win = false;
          for (int j : neighborhood[i]) {
            if (calculate_gte(ch->fitness, lambda_vector[j], z_point) < calculate_gte(population[j].fitness, lambda_vector[j], z_point)) { win = true; break; }
          }
          sc_children++;
          if (win) sc_success++;
        }
      }

      // Step 2.4: Neighboring solutions update
"""),
    ("  infoRun.close();\n", """  infoRun.close();
  ofstream sc(root_folder + "success.csv");
  sc << "children,success\\n" << sc_children << "," << sc_success << "\\n";
"""),
]


def analyze(out, instances, crossovers, budget):
    for inst in instances:
        print(f"\n### {inst}")
        rows = [{k: int(v) for k, v in next(csv.DictReader(open(f))).items()} for f in out.glob(f"runs/{inst}/blockcopy/*/bc_probe.csv")]
        if rows:
            t = {k: sum(r[k] for r in rows) for k in rows[0]}
            evaluated = max(1, t["calls"] - t["identical"])
            print(f"BlockCopy: turbinas da base alteradas {t['changed'] / t['required']:.1%} | filhos iguais a um pai {t['identical'] / t['calls']:.1%} | "
                  f"filho domina a base {t['child_dom_base'] / evaluated:.1%} | base domina o filho {t['base_dom_child'] / evaluated:.1%} | "
                  f"cortes por cruzamento {t['trimmed'] / t['calls']:.1f} | preenchimentos por cruzamento {t['fillers'] / t['calls']:.1f}")
        for cx in crossovers:
            files = list(out.glob(f"runs/{inst}/{cx}/*/success.csv"))
            if files:
                children = success = 0
                for f in files:
                    r = next(csv.DictReader(open(f)))
                    children += int(r["children"])
                    success += int(r["success"])
                print(f"  {cx:10s} sucesso (filho vence >= 1 vizinho, só crossover aplicado): {100 * success / max(1, children):.2f}%")
        fronts = {f: read_front(f) for f in out.glob(f"runs/{inst}/*/*/{inst}_moead_{budget}.txt")}
        if fronts:
            bounds = extremes(fronts.values())
            by = defaultdict(list)
            for f, front in fronts.items():
                by[f.parent.parent.name].append(hv_2d(front, *bounds, ref=1.1))
            for cx, values in sorted(by.items(), key=lambda kv: -st.mean(kv[1])):
                sd = st.stdev(values) if len(values) > 1 else 0.0
                print(f"  HV final {cx:10s} {st.mean(values):.4f} ± {sd:.4f} (n={len(values)})")


def main():
    parser = base_parser("D18: diagnóstico do BlockCopy (turbinas alteradas, sucesso e HV) contra onepoint e blockswap, com mutação random")
    parser.set_defaults(runs=3)
    parser.add_argument("--destination", choices=["foundation", "base-turbine"], default="foundation",
                        help="foundation: destino numa fundação qualquer (código atual); base-turbine: tentativa de correção da D18")
    parser.add_argument("--crossovers", nargs="+", default=["blockcopy", "onepoint", "blockswap"])
    args = parser.parse_args()
    if not args.analyze_only:
        blockcopy = COUNTERS + (REDESIGN if args.destination == "base-turbine" else [])
        binary = prepare(args.out, args.instances_dir, with_budget({BLOCKCOPY: blockcopy, MOEAD: SUCCESS}, args.budget))
        jobs = [(args.out / "runs" / inst / cx / str(r), [inst, args.angle, args.wind, cx, "random"])
                for inst in args.instances for cx in args.crossovers for r in range(1, args.runs + 1)]
        run_jobs(args.out, binary, jobs, args.workers)
    analyze(args.out, args.instances, args.crossovers, args.budget)


if __name__ == "__main__":
    main()
