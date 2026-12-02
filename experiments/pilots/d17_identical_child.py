import subprocess

from common import REPO, base_parser, prepare, run_jobs

CROSSOVER_FILES = [
    "src/global_modules/genetic_operators/crossover/crossover.cpp",
    "src/global_modules/genetic_operators/crossover/block_swap_crossover.cpp",
    "src/global_modules/genetic_operators/crossover/block_copy_crossover.cpp",
]
BUDGET = [("int stop_criteria = 1000000;", "int stop_criteria = 30000;")]


def generations(path):
    lines = [line for line in open(path) if line.startswith("Generation")]
    return int(lines[-1].split()[1]) if lines else None


def main():
    parser = base_parser("D17: gerações completadas com 30 mil avaliações, antes e depois da regra do filho idêntico")
    parser.set_defaults(instances=["A"], runs=1)
    parser.add_argument("--before", default="5305949b4", help="commit anterior à regra (os crossovers são lidos dele)")
    parser.add_argument("--crossovers", nargs="+", default=["onepoint", "blockswap"])
    args = parser.parse_args()
    if not args.analyze_only:
        for version in ("depois", "antes"):
            binary = prepare(args.out, args.instances_dir, {"main.cpp": BUDGET}, name=f"src_{version}")
            if version == "antes":
                for rel in CROSSOVER_FILES:
                    old = subprocess.run(["git", "-C", str(REPO), "show", f"{args.before}:src/moead/{rel}"],
                                         capture_output=True, text=True, check=True).stdout
                    (args.out / "src_antes" / rel).write_text(old)
                subprocess.run(["make", "-C", str(args.out / "src_antes"), "rebuild"], capture_output=True, check=True)
            jobs = [(args.out / "runs" / version / inst / cx / str(r), [inst, args.angle, args.wind, cx, "random"])
                    for inst in args.instances for cx in args.crossovers for r in range(1, args.runs + 1)]
            run_jobs(args.out, binary, jobs, args.workers)
    print(f"{'versão':8s} {'instância':10s} {'crossover':10s} gerações com 30 mil avaliações")
    for version in ("antes", "depois"):
        for inst in args.instances:
            for cx in args.crossovers:
                values = [generations(f) for f in args.out.glob(f"runs/{version}/{inst}/{cx}/*/infoRun.txt")]
                print(f"{version:8s} {inst:10s} {cx:10s} {values}")


if __name__ == "__main__":
    main()
