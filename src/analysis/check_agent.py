import csv
import hashlib
import os
import time

import numpy as np

from common import REPO, base_parser, prepare, run_jobs, with_budget

WARMUP_FRACTION = 0.3
BATCH_SIZE = 32
PAIR_ORDER = ["onepoint+random", "onepoint+worst", "onepoint+movement", "blockswap+random", "blockswap+worst", "blockswap+movement"]


def rows(folder):
    return list(csv.DictReader(open(folder / "decisions.csv")))[:-1]


def digest(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def tabular_state(row):
    improvement = min(2, int(float(row["log_dhv"]) * 3))
    count = round(float(row["stagnation"]) * 20)
    return improvement * 3 + (0 if count == 0 else (1 if count < 10 else 2))


def first_order(seed):
    return [PAIR_ORDER[int(i)] for i in np.random.default_rng(int(seed) + 4).permutation(len(PAIR_ORDER))]


def check_dqn(decisions, budget, seed):
    problems = []
    for r in decisions:
        early = int(r["evaluations"]) < WARMUP_FRACTION * budget
        if early and r["decided_by"] != "random":
            problems.append(f"decisão {r['decision']}: {r['decided_by']} antes de 30% do orçamento")
        if not early and r["decided_by"] not in ("dqn", "explore"):
            problems.append(f"decisão {r['decision']}: {r['decided_by']} depois de 30% do orçamento")
    return problems


def check_dual(decisions, budget, seed):
    order = first_order(seed)
    problems = []
    training_decision = BATCH_SIZE
    visited = {}
    for r in decisions:
        k, source = int(r["decision"]), r["decided_by"]
        if k < training_decision and source not in ("tabular", "explore"):
            problems.append(f"decisão {k}: {source} antes do início do treino da DQN")
        if k >= training_decision and int(r["evaluations"]) >= WARMUP_FRACTION * budget and source not in ("dqn", "explore"):
            problems.append(f"decisão {k}: {source} depois de 30% do orçamento")
        pair = f"{r['crossover']}+{r['mutation']}"
        if source == "tabular":
            state = tabular_state(r)
            seen = visited.setdefault(state, [])
            unvisited = [p for p in order if p not in seen]
            if unvisited and pair != unvisited[0]:
                problems.append(f"decisão {k}: estado {state} tinha par nunca usado ({unvisited[0]}), mas o tabular escolheu {pair}")
        seen = visited.setdefault(tabular_state(r), [])
        if pair not in seen:
            seen.append(pair)
    return problems


def main():
    parser = base_parser("Fase 4: confere os controladores dqn e dual (determinismo, quem decide em cada fase, ordem da tabela inicial e tempo)")
    parser.set_defaults(instances=["A"], budget=200000, runs=1)
    parser.add_argument("--seed", default="3")
    args = parser.parse_args()
    os.environ.setdefault("DAC_AGENT_SCRIPT", str(REPO / "src" / "agent" / "agent.py"))
    if not args.analyze_only:
        binary = prepare(args.out, args.instances_dir, with_budget({}, args.budget))
        elapsed = {}
        for inst in args.instances:
            for controller in ("fixed", "dqn", "dual"):
                for repetition in ("a", "b"):
                    start = time.time()
                    run_jobs(args.out, binary, [(args.out / "runs" / inst / controller / repetition,
                                                 [inst, args.angle, args.wind, "onepoint", "random", args.seed, controller])], 1)
                    elapsed[(inst, controller, repetition)] = time.time() - start
        for (inst, controller, repetition), seconds in sorted(elapsed.items()):
            print(f"tempo {inst} {controller}/{repetition}: {seconds:.1f} s")
    ok = True
    for inst in args.instances:
        for controller, checker in (("dqn", check_dqn), ("dual", check_dual)):
            a, b = args.out / "runs" / inst / controller / "a", args.out / "runs" / inst / controller / "b"
            same = digest(a / "decisions.csv") == digest(b / "decisions.csv")
            problems = checker(rows(a), args.budget, args.seed)
            print(f"{inst} {controller}: {len(rows(a))} decisões | mesma semente, mesmo decisions.csv: {'sim' if same else 'NÃO'} | "
                  f"{'regras conferem' if not problems else str(len(problems)) + ' divergências'}")
            for p in problems[:5]:
                print("   ", p)
            ok = ok and same and not problems
    print("\nResultado:", "tudo confere" if ok else "há divergências")


if __name__ == "__main__":
    main()
