import argparse
import math
import os
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src" / "moead"
REFERENCE_TURBINES = {
    "A": [26, 8], "B": [99], "C": [60, 30], "D": [170], "E": [7, 94, 36],
    "F": [132, 26], "G": [140], "H": [158, 30], "I": [313], "J": [136, 74, 25],
}


def base_parser(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--out", required=True, type=Path, help="pasta de trabalho e de resultados")
    parser.add_argument("--instances-dir", type=Path, default=Path(os.environ.get("WFLOP_INSTANCES", REPO / "instances")),
                        help="pasta com site/ (ou sites/) e wtg/; padrão: $WFLOP_INSTANCES ou <repo>/instances")
    parser.add_argument("--instances", nargs="+", default=["A", "240"])
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--angle", default="30")
    parser.add_argument("--wind", default="10")
    parser.add_argument("--budget", type=int, default=1000000, help="orçamento de avaliações; valores menores servem só para verificar os scripts")
    parser.add_argument("--analyze-only", action="store_true", help="só refaz a análise sobre resultados existentes")
    return parser


def with_budget(patches, budget):
    if budget == 1000000:
        return patches
    return {**patches, "main.cpp": [("int stop_criteria = 1000000;", f"int stop_criteria = {budget};")]}


def site_dir(instances_dir):
    for name in ("site", "sites"):
        if (instances_dir / name).is_dir():
            return instances_dir / name
    sys.exit(f"Não achei site/ nem sites/ em {instances_dir}")


def patch_file(path, replacements):
    text = path.read_text()
    for old, new in replacements:
        if old not in text:
            sys.exit(f"Trecho não encontrado em {path}:\n{old[:200]}")
        text = text.replace(old, new, 1)
    path.write_text(text)


def prepare(workdir, instances_dir, patches, name="src"):
    src = workdir / name
    if src.exists():
        shutil.rmtree(src)
    def ignore(folder, names):
        return [n for n in names if n.endswith(".o") or (n == "moead" and Path(folder) == SRC)]

    shutil.copytree(SRC, src, ignore=ignore)
    for relpath, replacements in patches.items():
        patch_file(src / relpath, replacements)
    result = subprocess.run(["make", "-C", str(src), "rebuild"], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(result.stdout[-3000:] + result.stderr[-3000:])
    inst = workdir / "instances"
    inst.mkdir(parents=True, exist_ok=True)
    for link, target in (("site", site_dir(instances_dir)), ("wtg", instances_dir / "wtg")):
        if not (inst / link).exists():
            (inst / link).symlink_to(target.resolve())
    (workdir / "work").mkdir(exist_ok=True)
    return src / "moead"


def run_jobs(workdir, binary, jobs, workers):
    def run(job):
        out, args = job
        out.mkdir(parents=True, exist_ok=True)
        with open(out / "stdout.txt", "w") as log:
            subprocess.run([str(binary), *map(str, args[:1]), str(out) + "/", *map(str, args[1:])],
                           cwd=workdir / "work", stdout=log, stderr=subprocess.STDOUT)
        print("ok", out, flush=True)

    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run, jobs))


def read_front(path):
    points = []
    for line in open(path):
        parts = line.split()
        if len(parts) >= 2:
            points.append((float(parts[0]), float(parts[1])))
    return points


def hv_2d(points, cost_min, cost_max, power_min, power_max, ref):
    normalized = sorted(((c - cost_min) / (cost_max - cost_min), (power_max - p) / (power_max - power_min)) for c, p in points)
    area, previous, best = 0.0, ref, math.inf
    for x, y in normalized:
        if y < best and x < ref and y < ref:
            area += (ref - x) * (previous - y)
            previous, best = y, y
    return area


def float32(value):
    return struct.unpack("f", struct.pack("f", float(value)))[0]


def curve_values(path, wind, tolerance=1e-3):
    rows = [tuple(float32(x) for x in line.split()[:3]) for line in open(path) if len(line.split()) >= 3]
    w = float32(wind)
    if w <= rows[0][0] + tolerance:
        return rows[0][1], rows[0][2]
    for (s0, p0, c0), (s1, p1, c1) in zip(rows, rows[1:]):
        if abs(s1 - w) <= tolerance:
            return p1, c1
        if s1 > w:
            f = (w - s0) / (s1 - s0)
            return p0 + f * (p1 - p0), c0 + f * (c1 - c0)
    return rows[-1][1], rows[-1][2]


def curve_power(path, wind):
    return curve_values(path, wind)[0]


def turbines_per_zone(instance, instances_dir):
    if instance in REFERENCE_TURBINES:
        return REFERENCE_TURBINES[instance]
    return [int(x) for x in (site_dir(instances_dir) / instance / "turbines_per_zone.txt").read_text().split()]


def d5_bounds(instance, instances_dir, wind):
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
    fixed = sum(1 for line in open(folder / "fixed_wf.txt") if line.strip())
    mobile_power = curve_power(instances_dir / "wtg" / "NREL-15-240.txt", wind)
    fixed_power = curve_power(instances_dir / "wtg" / "NREL-10-179.txt", wind)
    power_max = 0.6127 * wind ** 3 * (sum(quota) * mobile_power + fixed * fixed_power)
    return cost_min, cost_max, 0.0, power_max


def wind_scenarios():
    table = {}
    for line in open(REPO / "scripts" / "wind_scenarios.txt"):
        parts = line.split()
        if parts and parts[0] != "instance":
            table[(parts[0], int(parts[1]))] = (parts[2], parts[3])
    return table


def area_under_curve(rows, budget):
    points = [(int(x["evaluations"]), float(x["hypervolume"])) for x in rows]
    area = 0.0
    for (e0, h0), (e1, _) in zip(points, points[1:] + [(budget, None)]):
        area += h0 * (min(e1, budget) - min(e0, budget))
    return area / budget


def wilcoxon(differences):
    values = [d for d in differences if d != 0]
    n = len(values)
    if n == 0:
        return 1.0
    order = sorted(range(n), key=lambda i: abs(values[i]))
    ranks = [0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(values[order[j + 1]]) == abs(values[order[i]]):
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = i + j + 2
        i = j + 1
    total = sum(ranks)
    counts = [0] * (total + 1)
    counts[0] = 1
    for r in ranks:
        for s in range(total, r - 1, -1):
            counts[s] += counts[s - r]
    positive = sum(r for r, v in zip(ranks, values) if v > 0)
    lower = sum(counts[:positive + 1]) / 2 ** n
    upper = sum(counts[positive:]) / 2 ** n
    return min(1.0, 2 * min(lower, upper))


def hv_at(rows, evaluations, budget):
    if evaluations >= budget:
        return float(rows[-1]["hypervolume"])
    return float([x for x in rows if int(x["evaluations"]) <= evaluations][-1]["hypervolume"])
