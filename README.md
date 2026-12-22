# Muse Glimmer 1.5 + opencode on Terminal-Bench 2.0

Meta's open model **Muse Glimmer 1.5**, run as a coding agent in **opencode**, on 10 random **Terminal-Bench 2.0**
tasks through **OpenRouter**.

## Result: 8 of 10 passed, 3 of the 4 hard tasks, for $0.74

Latest run, [`2026-12-21-seed-20261221`](runs/2026-12-21-seed-20261221/Result.md): 10 of the 89 tasks drawn at
random with seed 20261221 (1 easy, 5 medium, 4 hard), one trial each, each task's own time limit.

| Task | Difficulty | Result | Tests | Agent time | Tool calls | Output tokens | Cost | Note |
|---|---|---|---|---|---|---|---|---|
| `caffe-cifar-10` | medium | ❌ fail | 1/6 | 20m 00s | 33 | 3,094 | $0.037 | AgentTimeoutError, rerun (glimmer-r2) |
| `chess-best-move` | medium | ✅ pass | 1/1 | 0m 49s | 11 | 1,238 | $0.020 |  |
| `circuit-fibsqrt` | hard | ✅ pass | 3/3 | 2m 45s | 13 | 2,918 | $0.035 |  |
| `crack-7z-hash` | medium | ✅ pass | 2/2 | 6m 18s | 12 | 1,231 | $0.013 |  |
| `fix-git` | easy | ✅ pass | 2/2 | 0m 16s | 7 | 1,093 | $0.008 |  |
| `fix-ocaml-gc` | hard | ✅ pass | 1/1 | 27m 44s | 83 | 10,117 | $0.164 |  |
| `path-tracing` | hard | ✅ pass | 5/5 | 4m 06s | 48 | 9,256 | $0.205 |  |
| `regex-chess` | hard | ❌ fail | 1/4 | 5m 52s | 53 | 13,268 | $0.118 |  |
| `vulnerable-secret` | medium | ✅ pass | 3/3 | 0m 24s | 9 | 1,244 | $0.014 |  |
| `winning-avg-corewars` | medium | ✅ pass | 3/3 | 1m 57s | 30 | 4,209 | $0.051 |  |

**Passed 8/10.** Agent time 70.2 min, 299 tool calls. Cost $0.68, every trial included.
Tokens: 47,668 output; input 6,997,961, of which 6,109,952 read from cache.

Earlier trial, not counted: `caffe-cifar-10` in job `glimmer`: fail, 1/6 tests, $0.011, NonZeroAgentExitCodeError, infra.

- **`regex-chess` (hard), a real miss.** Glimmer wrote a 19,136-rule regex move generator, checked it against the
  task's example game and on random positions, and reported it done. The hidden tests play three other games; it
  failed all three.
- **`caffe-cifar-10` (medium), out of time.** The first trial stopped when the connection to OpenRouter dropped, so
  it was run once more. The rerun built Caffe and downloaded CIFAR-10, then hit the task's 20-minute limit while
  preparing the training data, on the single CPU the task allows. The rerun is the one counted.
- **`fix-ocaml-gc` (hard)** took the longest: 83 tool calls over 28 minutes to find and fix a bug in OCaml's
  garbage collector.
- **Cost:** OpenRouter billed $0.74 for the whole run, the rerun included; the table's $0.68 is Harbor's estimate
  from token counts. Most input is read from cache, which OpenRouter prices far below fresh input.

**How to read the table.** *Tests* is the task's own checks passed out of how many it has; each task has its own
number (`chess-best-move` has 1, `caffe-cifar-10` has 6). A task passes only when every check passes, so 1/4 is a
fail. *Agent time* is the agent's working time, not the container setup or the tests.

**What this is and isn't.** One trial per task on one random draw: what Glimmer did on these 10 tasks, not a
benchmark score. Draw your own tasks with a different seed and see (below).

## Same tasks, another agent: FreeHand passed 9 of 10

[`2026-12-22-freehand-seed-20261221`](runs/2026-12-22-freehand-seed-20261221/Result.md) ran the same 10 tasks,
model, provider pin and settings through [FreeHand](https://pypi.org/project/freehand-ai/) 0.1.5 instead of
opencode (`run-freehand.sh`, `agents/freehand_agent.py`, `config/freehand-glimmer.json`).

| | opencode 2.4.5 | FreeHand 0.1.5 |
|---|---|---|
| Passed | 8/10 (3 of 4 hard) | **9/10 (4 of 4 hard)** |
| `regex-chess` (hard) | ❌ 1/4 | ✅ 4/4 |
| `caffe-cifar-10` (medium) | ❌ out of time | ❌ out of time |
| Agent time | 70.2 min | 90.2 min |
| Tool calls | 299 | 316 |
| Output tokens | 47,668 | 238,399 |
| Billed by OpenRouter | $0.74 | $1.72 |

Both used their own reruns: opencode's `caffe-cifar-10` lost its connection to OpenRouter, and two of FreeHand's
trials could not be graded because the tests could not download Python. One trial per task: a difference of one
task is not a verdict on the agents.

## Watch the videos

<table>
  <tr>
    <td align="center"><a href="https://youtu.be/QRIbY7xcx7k"><img src="https://i.ytimg.com/vi/QRIbY7xcx7k/maxresdefault.jpg" height="270" alt="Episode: Muse Glimmer 1.5 as a Coding Agent on Terminal-Bench 2.0"></a></td>
    <td align="center"><a href="https://youtube.com/shorts/dlwf8vdRY_E"><img src="https://i.ytimg.com/vi/dlwf8vdRY_E/oardefault.jpg" height="270" alt="Short: Glimmer 1.5 in opencode Passes 8 of 10 Terminal-Bench Tasks for $0.68"></a></td>
  </tr>
  <tr>
    <td align="center">▶ <a href="https://youtu.be/QRIbY7xcx7k"><b>Full episode</b></a></td>
    <td align="center">▶ <a href="https://youtube.com/shorts/dlwf8vdRY_E"><b>Short</b></a></td>
  </tr>
</table>

The Short's $0.68 is Harbor's estimate; the $0.74 above is what OpenRouter billed, the rerun included.

## See every step in Harbor's viewer

Every trial's full record is committed, so you can browse this run step by step without an API key or running
anything. You need Harbor installed (`uv tool install harbor==0.28.0`); then, from the repo folder:

```bash
harbor view runs/2026-12-21-seed-20261221      # then open http://127.0.0.1:8080
```

- **Jobs:** `glimmer` is the main run, `glimmer-r2` the `caffe-cifar-10` rerun, each with its score, time and cost.
- **A trial** (click a task): the reward and any error, a token and timing breakdown, and its tabs.
- **Trajectory tab:** every step the agent took, in order: the model's reasoning, the command it ran, the command's
  output, and each step's tokens and cost. This is where you see *how* Glimmer solved `fix-ocaml-gc`, or why its
  `regex-chess` answer missed.
- **Verifier tab:** the task's tests and which ones passed.

The viewer works the same on your own runs: `harbor view runs/<your-run>`.

## Try it yourself

No GPU needed: a few cents a task. Everything here is small and readable: one run script, one opencode config,
three helper scripts. Use it to try Glimmer on your own task selection, or as a starting point for testing another
model with opencode.

### What you need

- Docker (Docker Desktop on a Mac works; each task runs in its own container)
- Harbor 0.28.0, the harness Terminal-Bench runs on: `uv tool install harbor==0.28.0`
- Python 3.11 or later, and bash
- An [OpenRouter](https://openrouter.ai) API key with a few dollars of credit

### Setup (once)

```bash
cp .env.example .env              # then put your key in .env: OPENROUTER_KEY=sk-or-...
setup/get-tasks.sh                # the 89 Terminal-Bench 2.0 tasks, into ~/.harbor-data/terminal-bench
setup/build-opencode.sh           # opencode 2.4.5 for the task containers, built once (a few minutes)
```

Why the build step: Harbor's opencode installer stops at the 1.x line, and installing opencode inside every task
costs about 3.5 minutes. The build makes opencode 2.4.5 once, and `run.sh` mounts it read-only into each task.

### Run

```bash
./run.sh runs/try fix-git                                     # one task
mkdir -p runs/seed-42
python3 scripts/pick.py 42 > runs/seed-42/tasks.txt           # 10 random tasks, reproducible from the seed
./run.sh runs/seed-42 --from runs/seed-42/tasks.txt           # run them
python3 scripts/report.py runs/seed-42                        # the results as a Markdown table
harbor view runs/seed-42                                      # every step, in your browser (see above)
python3 scripts/scrub.py runs/seed-42                         # remove your key before you commit a run
```

### The settings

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

## All runs

Each run folder in `runs/` holds the tasks drawn, Harbor's full record of every trial (the agent's log and
trajectory, the tests' output) and its `Result.md`.

opencode's internal undo snapshots (`xdg-data/opencode/snapshot/`) are left out: their paths are too long to check out
on Windows by default. Each trial's logs and trajectory are still here, and `scripts/report.py` doesn't use the snapshots.

| Run | Tasks | Passed | Cost |
|---|---|---|---|
| [`2026-12-21-seed-20261221`](runs/2026-12-21-seed-20261221/Result.md) | 10 drawn at random, seed 20261221: 1 easy, 5 medium, 4 hard | **8/10** (3 of 4 hard) | $0.74 |
| [`2026-12-22-freehand-seed-20261221`](runs/2026-12-22-freehand-seed-20261221/Result.md) | the same 10, with FreeHand 0.1.5 instead of opencode | **9/10** (4 of 4 hard) | $1.72 |

## Files

```
run.sh                       run tasks with opencode + Glimmer on OpenRouter
run-freehand.sh              the same with FreeHand
agents/freehand_agent.py     FreeHand as a Harbor agent
config/freehand-glimmer.json FreeHand's model, provider and settings
config/opencode-glimmer.json the model, the provider and every setting
versions.env                 pinned versions
setup/get-tasks.sh           download Terminal-Bench 2.0
setup/build-opencode.sh      build opencode once for the task containers
setup/build-freehand.sh      build FreeHand once for the task containers
scripts/pick.py              draw N random tasks from a seed
scripts/report.py            a run's results as Markdown
scripts/scrub.py             remove the key from a run before committing it
runs/                        the runs, each with its Result.md
```

## License

Apache 2.0, the same license as Muse Glimmer 1.5's weights. Terminal-Bench tasks are downloaded from their own
registry and are not part of this repo.
