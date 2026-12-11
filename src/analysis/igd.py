import argparse
import csv
import os
from pathlib import Path

import numpy as np

from collect import CONFIGURATIONS
from common import REPO, d5_bounds, read_front

CHECKPOINTS = [25000] + list(range(50000, 300001, 50000)) + list(range(400000, 1000001, 100000))


def read_wind(run_dirs):
    for run_dir in run_dirs:
        log = run_dir / "log.txt"
        if log.exists():
            for line in open(log):
                key, _, value = line.partition(":")
                if key.strip() == "Wind":
                    return float(value)
    return None


def non_dominated(points):
    best_power, front = -np.inf, []
    for cost, power in sorted(points, key=lambda p: (p[0], -p[1])):
        if power > best_power:
            front.append((cost, power))
            best_power = power
    return front


def normalize(points, bounds):
    cost_min, cost_max, _, power_max = bounds
    return np.array([((c - cost_min) / (cost_max - cost_min), (power_max - p) / power_max) for c, p in points])


def igd(front, reference):
    difference = front[None, :, :] - reference[:, None, :]
    plain = np.sqrt((difference ** 2).sum(axis=2)).min(axis=1).mean()
    plus = np.sqrt((np.maximum(difference, 0.0) ** 2).sum(axis=2)).min(axis=1).mean()
    return plain, plus


def compute(instance_dir, instances_dir, runs):
    instance = instance_dir.name
    rows = {configuration: {"igd": [], "igdplus": []} for configuration in CONFIGURATIONS}
    for run in range(1, runs + 1):
        run_dirs = [instance_dir / configuration / str(run) for configuration in CONFIGURATIONS]
        wind = read_wind(run_dirs)
        if wind is None:
            continue
        bounds = d5_bounds(instance, instances_dir, wind)

        fronts = {}
        for configuration, run_dir in zip(CONFIGURATIONS, run_dirs):
            for e in CHECKPOINTS:
                path = run_dir / f"{instance}_moead_{e}.txt"
                if path.exists():
                    fronts[(configuration, e)] = read_front(path)
        if not fronts:
            continue
        reference = normalize(non_dominated([p for front in fronts.values() for p in front]), bounds)

        for configuration in CONFIGURATIONS:
            plain_row, plus_row = [run], [run]
            for e in CHECKPOINTS:
                front = fronts.get((configuration, e))
                if front:
                    plain, plus = igd(normalize(front, bounds), reference)
                    plain_row.append(f"{plain:.6g}")
                    plus_row.append(f"{plus:.6g}")
                else:
                    plain_row.append("")
                    plus_row.append("")
            if any(cell != "" for cell in plain_row[1:]):
                rows[configuration]["igd"].append(plain_row)
                rows[configuration]["igdplus"].append(plus_row)

    for configuration, metrics in rows.items():
        for metric, metric_rows in metrics.items():
            if metric_rows:
                with open(instance_dir / f"{metric}_{configuration}.csv", "w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["run"] + CHECKPOINTS)
                    writer.writerows(metric_rows)
    counts = ", ".join(f"{c} {len(rows[c]['igd'])}" for c in CONFIGURATIONS)
    print(f"{instance}: IGD e IGD+ por execução em igd_<configuração>.csv e igdplus_<configuração>.csv ({counts})")


def main():
    parser = argparse.ArgumentParser(description="Calcula o IGD e o IGD+ das frentes salvas em cada ponto de parada, com uma frente de referência por execução (as 6 configurações da mesma execução) e os limites da instância no vento da execução (D5)")
    parser.add_argument("instance_dirs", nargs="+", type=Path, help="pastas dataset/result/<instância>")
    parser.add_argument("--instances-dir", type=Path, default=Path(os.environ.get("WFLOP_INSTANCES", REPO / "instances")), help="pasta com site/ (ou sites/) e wtg/")
    parser.add_argument("--runs", type=int, default=20, help="execuções por configuração")
    args = parser.parse_args()
    for instance_dir in args.instance_dirs:
        compute(instance_dir, args.instances_dir, args.runs)


if __name__ == "__main__":
    main()
