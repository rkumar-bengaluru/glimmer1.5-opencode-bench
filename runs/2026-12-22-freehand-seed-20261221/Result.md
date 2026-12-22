# 2026-12-22, seed 20261221: Muse Glimmer 1.5 + FreeHand on the same 10 Terminal-Bench 2.0 tasks

**Setup:** FreeHand 0.1.5 (`agents/freehand_agent.py`, `run-freehand.sh`) with Muse Glimmer 1.5 on OpenRouter
(DeepInfra pinned, no fallbacks) and the same settings as the opencode run (`config/freehand-glimmer.json`:
reasoning effort high, temperature 1.0, top-p 0.95, top-k 64, 64K context, 8,192-token replies). The same 10 tasks
as [`2026-12-21-seed-20261221`](../2026-12-21-seed-20261221/Result.md) (`tasks.txt`): one trial per task, one task at a
time, each task's own time limit. Versions in `versions.env`. Run on a Mac with Docker Desktop limited to 4.5 GB.
Only the agent differs from the opencode run.

## Results

| Task | Difficulty | Result | Tests | Agent time | Tool calls | Output tokens | Cost | Note |
|---|---|---|---|---|---|---|---|---|
| `caffe-cifar-10` | medium | ❌ fail | 1/6 | 20m 01s | 49 | 0 | $0.000 | AgentTimeoutError, rerun (freehand-r2) |
| `chess-best-move` | medium | ✅ pass | 1/1 | 3m 47s | 17 | 10,059 | $0.042 | rerun (freehand-r2) |
| `circuit-fibsqrt` | hard | ✅ pass | 3/3 | 3m 17s | 16 | 31,531 | $0.103 |  |
| `crack-7z-hash` | medium | ✅ pass | 2/2 | 10m 30s | 50 | 29,628 | $0.205 |  |
| `fix-git` | easy | ✅ pass | 2/2 | 0m 18s | 9 | 2,948 | $0.013 |  |
| `fix-ocaml-gc` | hard | ✅ pass | 1/1 | 32m 17s | 59 | 23,225 | $0.252 |  |
| `path-tracing` | hard | ✅ pass | 5/5 | 1m 43s | 19 | 26,641 | $0.101 |  |
| `regex-chess` | hard | ✅ pass | 4/4 | 13m 06s | 34 | 61,197 | $0.215 |  |
| `vulnerable-secret` | medium | ✅ pass | 3/3 | 0m 15s | 6 | 3,332 | $0.013 |  |
| `winning-avg-corewars` | medium | ✅ pass | 3/3 | 4m 57s | 57 | 49,838 | $0.203 |  |

**Passed 9/10.** Agent time 90.2 min, 316 tool calls. Cost $1.17, every trial included.
Tokens: 238,399 output; input 8,596,693, of which 6,607,616 read from cache.

Earlier trial, not counted: `caffe-cifar-10` in job `freehand`: fail, 0/0 tests, $0.000, AgentTimeoutError, infra.

Earlier trial, not counted: `chess-best-move` in job `freehand`: fail, 0/0 tests, $0.022, infra.

## What happened

- **Passed 9/10, all 4 hard tasks.** `regex-chess`, opencode's real miss, passed 4/4: FreeHand tested its move
  generator against random positions over several seeds and fixed what they found before it stopped.
- **`caffe-cifar-10` (medium), out of time again.** It built Caffe, converted CIFAR-10 and started the 500-iteration
  training run, a step further than opencode, and was debugging the slow training on the task's single CPU when the
  20-minute limit hit.
- **Two reruns, for the grader, not the agent.** In the first job the tests of `caffe-cifar-10` and
  `chess-best-move` could not download their Python (`Failed to download ... operation timed out`, flagged "infra"),
  so neither trial was graded. Both were run once more as job `freehand-r2`, as opencode's run reran its infra
  failure; the reruns are the ones counted. `chess-best-move` gave the same answer both times.
- **More tokens per task.** FreeHand wrote 238,399 output tokens against opencode's 47,668 (about 5x), for
  about as many tool calls (316 against 299), and 20 more minutes of agent time (90.2 against 70.2).

## Cost

The table's $1.17 is FreeHand's own estimate from token counts. It leaves out both `caffe-cifar-10` trials: FreeHand
writes its usage only when it finishes, and the time limit killed it first (the table counts their tool calls from
the log). The OpenRouter key's usage went from $1.134, after the opencode run, to $2.858: **$1.72** for this run, the
reruns and two smoke tests (about $0.03), so the two caffe trials cost roughly $0.5 together.

## Read it yourself

`harbor view runs/2026-12-22-freehand-seed-20261221` shows every trial step by step. Job `freehand` is the main run, `freehand-r2` the two reruns.

This is one trial per task on one random draw: what Glimmer did through FreeHand on these 10 tasks, not a benchmark
score.
