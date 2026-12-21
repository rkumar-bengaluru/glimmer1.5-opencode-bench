"""Draw N random tasks from Terminal-Bench 2.0, reproducibly: the same seed always gives the same tasks.

    python3 scripts/pick.py <seed> [n=10] > runs/<run>/tasks.txt

Prints a tasks file for run.sh --from: a comment header (seed, dataset, each task's difficulty, category and the
memory its container asks for), then one task name per line. Tasks are drawn from the sorted list of task folders,
so the draw does not depend on the file system's order.
"""
import os, pathlib, random, sys, tomllib

root = pathlib.Path(os.environ.get("TASKS_DIR", pathlib.Path.home() / ".harbor-data/terminal-bench"))
seed, n = int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 10
names = sorted(p.parent.name for p in root.glob("*/task.toml"))
assert len(names) >= n, f"only {len(names)} tasks in {root}: run setup/get-tasks.sh"
picked = sorted(random.Random(seed).sample(names, n))
print(f"# {n} of {len(names)} Terminal-Bench 2.0 tasks, drawn by scripts/pick.py with seed {seed}")
for t in picked:
    m = tomllib.loads((root / t / "task.toml").read_text())
    meta, env = m.get("metadata", {}), m.get("environment", {})
    print(f"# {t}: {meta.get('difficulty')}, {meta.get('category')}, memory {env.get('memory')}")
print("\n".join(picked))
