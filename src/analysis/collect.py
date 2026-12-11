import argparse
import csv
from pathlib import Path

from common import hv_at

CONFIGURATIONS = ["sem_agente_onepoint_random", "sem_agente_blockswap_worst", "sem_agente_windstrip_worst", "dqn_sem_mitigacao", "aquecimento", "dual_agent"]
LOG_FIELDS = {"Seed": "seed", "Wind": "wind", "Angle": "angle", "Exit status": "exit_status", "Duration (s)": "duration_s"}
STEP = 2000


def read_log(path):
    values = {field: "" for field in LOG_FIELDS.values()}
    if path.exists():
        for line in open(path):
            key, _, value = line.partition(":")
            if key.strip() in LOG_FIELDS:
                values[LOG_FIELDS[key.strip()]] = value.strip()
    return values


def collect(instance_dir, expected_runs, budget):
    grid = list(range(STEP, budget + 1, STEP))
    run_rows = []
    for configuration in CONFIGURATIONS:
        hv_rows = []
        folder = instance_dir / configuration
        runs = sorted({int(p.name) for p in folder.iterdir() if p.name.isdigit()} | set(range(1, expected_runs + 1))) if folder.exists() else list(range(1, expected_runs + 1))
        for run in runs:
            run_dir = folder / str(run)
            log = read_log(run_dir / "log.txt")
            decisions_file = run_dir / "decisions.csv"
            rows = list(csv.DictReader(open(decisions_file))) if log["exit_status"] == "0" and decisions_file.exists() else []
            run_rows.append({"configuration": configuration, "run": run, **log, "decisions": len(rows)})
            if rows:
                hv_rows.append([run] + [hv_at(rows, e, budget) for e in grid])

        if hv_rows:
            (instance_dir / "hv").mkdir(exist_ok=True)
            with open(instance_dir / "hv" / f"hv_{configuration}.csv", "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["run"] + grid)
                writer.writerows(hv_rows)

    with open(instance_dir / "runs.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["configuration", "run", *LOG_FIELDS.values(), "decisions"])
        writer.writeheader()
        writer.writerows(run_rows)

    missing = [f"{r['configuration']}/{r['run']}" for r in run_rows if r["decisions"] == 0]
    print(f"{instance_dir.name}: {len(run_rows) - len(missing)} de {len(run_rows)} execuções completas; HV a cada {STEP} avaliações em hv/hv_<configuração>.csv")
    if missing:
        print(f"  faltando ou com erro: {', '.join(missing)}")


def main():
    parser = argparse.ArgumentParser(description="Gera, para cada instância, hv/hv_<configuração>.csv (uma linha por execução, uma coluna a cada 2.000 avaliações) e runs.csv")
    parser.add_argument("instance_dirs", nargs="+", type=Path, help="pastas dataset/result/<instância>")
    parser.add_argument("--runs", type=int, default=20, help="execuções esperadas por configuração")
    parser.add_argument("--budget", type=int, default=1000000, help="orçamento de avaliações das execuções")
    args = parser.parse_args()
    for instance_dir in args.instance_dirs:
        collect(instance_dir, args.runs, args.budget)


if __name__ == "__main__":
    main()
