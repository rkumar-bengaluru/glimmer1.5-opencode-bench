# 2026-12-21, seed 20261221: Muse Glimmer 1.5 + opencode on 10 random Terminal-Bench 2.0 tasks

**Setup:** opencode 2.4.5 with Muse Glimmer 1.5 on OpenRouter (DeepInfra pinned, no fallbacks), the settings in
`config/opencode-glimmer.json` (reasoning effort high, Meta's sampling). 10 of the 89 Terminal-Bench 2.0 tasks,
drawn by `scripts/pick.py 20261221` (`tasks.txt`): 1 easy, 5 medium, 4 hard. One trial per task, one task at a
time, each task's own time limit. Versions in `versions.env`. Run on a Mac with Docker Desktop limited to 4.5 GB.

## Results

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

## What happened

- **Passed 8/10, including 3 of the 4 hard tasks** (`circuit-fibsqrt`, `fix-ocaml-gc`, `path-tracing`).
  `fix-ocaml-gc` was the longest: 83 tool calls over 28 minutes to find and fix a bug in OCaml's garbage collector.
- **`regex-chess` (hard), a real miss.** Glimmer wrote a 19,136-rule regex move generator, checked it against the
  task's own example game and against python-chess on random positions, and reported it done. The hidden tests
  play three other games; it failed all three.
- **`caffe-cifar-10` (medium), out of time.** The first trial stopped when the connection to OpenRouter dropped
  (`ECONNRESET`, flagged "infra"), so it was run once more, as earlier runs of this kind were. The rerun built Caffe,
  downloaded CIFAR-10 and was converting the data for training when the task's 20-minute limit hit (the task gives
  the container 1 CPU). The rerun is the one counted.

## Cost

OpenRouter billed **$0.74** for the whole run, the rerun included (the key's usage went from $0.391 to $1.134).
Harbor's own estimate from token counts is $0.68. Most input tokens were read from cache, which OpenRouter prices
far below fresh input.

## Read it yourself

`harbor view runs/2026-12-21-seed-20261221` shows every trial step by step: the model's reasoning, each command and
its output, and the tests' results. Job `glimmer` is the main run, `glimmer-r2` the rerun.

This is one trial per task on one random draw: what Glimmer did on these 10 tasks, not a benchmark score.
