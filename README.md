# Muse Glimmer 1.5 + opencode on Terminal-Bench 2.0

Run Meta's open model **Muse Glimmer 1.5** as a coding agent in **opencode**, on real **Terminal-Bench 2.0** tasks,
through **OpenRouter**, and read what it did step by step. No GPU needed: a few cents a task.

Everything here is small and readable: one run script, one opencode config, three helper scripts. Use it to try
Glimmer on your own task selection, or as a starting point for testing another model with opencode.

## What you need

- Docker (Docker Desktop on a Mac works; each task runs in its own container)
- Harbor 0.28.0, the harness Terminal-Bench runs on: `uv tool install harbor==0.28.0`
- Python 3.11 or later, and bash
- An [OpenRouter](https://openrouter.ai) API key with a few dollars of credit

## Setup (once)

```bash
cp .env.example .env              # then put your key in .env: OPENROUTER_KEY=sk-or-...
setup/get-tasks.sh                # the 89 Terminal-Bench 2.0 tasks, into ~/.harbor-data/terminal-bench
setup/build-opencode.sh           # opencode 2.4.5 for the task containers, built once (a few minutes)
```

Why the build step: Harbor's opencode installer stops at the 1.x line, and installing opencode inside every task
costs about 3.5 minutes. The build makes opencode 2.4.5 once, and `run.sh` mounts it read-only into each task.

## Run

```bash
./run.sh runs/try fix-git                                     # one task
mkdir -p runs/seed-42
python3 scripts/pick.py 42 > runs/seed-42/tasks.txt           # 10 random tasks, reproducible from the seed
./run.sh runs/seed-42 --from runs/seed-42/tasks.txt           # run them
python3 scripts/report.py runs/seed-42                        # the results as a Markdown table
harbor view runs/seed-42                                      # every step the agent took, in your browser
python3 scripts/scrub.py runs/seed-42                         # remove your key before you commit a run
```

## The settings

`config/opencode-glimmer.json` holds every model setting opencode sends:

| Setting | Value | Why |
|---|---|---|
| Model | `meta/muse-glimmer-1.5` on OpenRouter | |
| Provider | DeepInfra, pinned, no fallbacks | every request goes to the same servers |
| Reasoning effort | `high` | Meta's advice for coding and agent work |
| Sampling | temperature 1.0, top-p 0.95, top-k 64 | Meta's recommended settings |
| Context, reply cap | 64K tokens, 8,192 tokens per reply | |

Reasoning effort is checked, not assumed: the same prompt sent with `low` and with `high` gave 250 to 330 reasoning
tokens against 1,000 to 1,500, so OpenRouter passes the setting through.

Each task keeps Terminal-Bench's own time limit; nothing is raised. Pinned versions are in `versions.env`, and
`run.sh` copies that file into every run.

## Results

Each run folder in `runs/` holds the tasks drawn, Harbor's full record of every trial (the agent's log and
trajectory, the tests' output) and a `Result.md`.

| Run | Tasks | Passed | Cost |
|---|---|---|---|
| [`2026-12-21-seed-20261221`](runs/2026-12-21-seed-20261221/Result.md) | 10 drawn at random, seed 20261221: 1 easy, 5 medium, 4 hard | **8/10** (3 of 4 hard) | $0.74 |

One trial per task: a single draw of 10 tasks is a small sample, so read it as what Glimmer did on these tasks, not
as a benchmark score.

## Files

```
run.sh                       run tasks with opencode + Glimmer on OpenRouter
config/opencode-glimmer.json the model, the provider and every setting
versions.env                 pinned versions
setup/get-tasks.sh           download Terminal-Bench 2.0
setup/build-opencode.sh      build opencode once for the task containers
scripts/pick.py              draw N random tasks from a seed
scripts/report.py            a run's results as Markdown
scripts/scrub.py             remove the key from a run before committing it
runs/                        the runs, each with its Result.md
```

## License

Apache 2.0, the same license as Muse Glimmer 1.5's weights. Terminal-Bench tasks are downloaded from their own
registry and are not part of this repo.
