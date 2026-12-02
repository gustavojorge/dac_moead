import argparse
import os
from pathlib import Path

from common import REPO, d5_bounds, read_front


def main():
    parser = argparse.ArgumentParser(description="D5: limites exatos da instância comparados às frentes finais do piloto da D1")
    parser.add_argument("--d1", required=True, type=Path, help="pasta --out do d1_operator_pairs.py")
    parser.add_argument("--d3", type=Path, help="pasta --out do d3_decision_interval.py (arquivo aos 10 mil avaliações)")
    parser.add_argument("--instances-dir", type=Path, default=Path(os.environ.get("WFLOP_INSTANCES", REPO / "instances")))
    parser.add_argument("--instances", nargs="+", default=["A", "240"])
    parser.add_argument("--wind", type=float, default=10.0)
    parser.add_argument("--budget", type=int, default=1000000)
    args = parser.parse_args()

    for inst in args.instances:
        cost_min, cost_max, power_min, power_max = d5_bounds(inst, args.instances_dir, args.wind)
        points = [p for f in args.d1.glob(f"runs/{inst}/*/*/{inst}_moead_{args.budget}.txt") for p in read_front(f)]
        if not points:
            continue
        fc, fp = [p[0] for p in points], [p[1] for p in points]
        print(f"\n### {inst} (vento {args.wind:g} m/s)")
        print(f"custo: limites [{cost_min:,.0f}; {cost_max:,.0f}] | frentes finais [{min(fc):,.0f}; {max(fc):,.0f}] | "
              f"faixa ocupada {(min(fc) - cost_min) / (cost_max - cost_min):.0%} a {(max(fc) - cost_min) / (cost_max - cost_min):.0%}")
        print(f"potência: limites [0; {power_max:,.0f}] | frentes finais [{min(fp):,.0f}; {max(fp):,.0f}] | "
              f"faixa ocupada {min(fp) / power_max:.0%} a {max(fp) / power_max:.0%}")
        if args.d3:
            initial = []
            for f in args.d3.glob(f"runs/{inst}/*/k_10000_*_0.txt"):
                initial += [float(line.split()[3]) for line in open(f) if len(line.split()) == 4 and line.split()[0] == "0"]
            if initial:
                low = min(initial)
                print(f"alternativa descartada, potência mínima do arquivo aos 10 mil avaliações = {low:,.0f}: "
                      f"a frente final iria de {(min(fp) - low) / (power_max - low):.0%} a {(max(fp) - low) / (power_max - low):.0%} da escala")


if __name__ == "__main__":
    main()
