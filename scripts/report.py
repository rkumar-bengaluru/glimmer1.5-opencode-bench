"""A run's results as Markdown: one row per task, then the totals. Feeds the run's Result.md.

    python3 scripts/report.py runs/<run>

Reads Harbor's result.json and verifier output for each trial, and the agent's own log for tokens and tool calls
(opencode's, or Freehand's last event, its `result`). Cost is Harbor's: for opencode from the token counts and
OpenRouter's prices, for Freehand its own. A trial is flagged "infra" when the agent was not the
cause: the verifier could not download its test tools, or the connection to the model provider dropped. A task
run again (a rerun job, e.g. JOB=glimmer-r2) is counted once, by its latest job; the earlier trial is listed below.
"""
import json, os, pathlib, re, sys, tomllib
from datetime import datetime

TASKS = pathlib.Path(os.environ.get("TASKS_DIR", pathlib.Path.home() / ".harbor-data/terminal-bench"))


def seconds(phase):
    if not phase or not phase.get("finished_at"):
        return None
    t = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return int((t(phase["finished_at"]) - t(phase["started_at"])).total_seconds())


def tokens(log: pathlib.Path) -> dict:
    tok = dict(input=0, cached=0, output=0)
    for line in log.read_text(errors="replace").splitlines() if log.exists() else []:
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("type") == "step_finish":
            k = e["part"].get("tokens") or {}
            tok["input"] += k.get("input", 0)
            tok["cached"] += (k.get("cache") or {}).get("read", 0)
            tok["output"] += k.get("output", 0)
    return tok


def freehand(trial: pathlib.Path) -> tuple[dict, int] | None:
    """Freehand's tokens (input without the cached part, as opencode counts it) and tool calls, from its `result`."""
    log = trial / "agent/freehand.jsonl"
    lines = log.read_text(errors="replace").splitlines() if log.exists() else []
    try:
        e = json.loads(lines[-1]) if lines else {}
    except json.JSONDecodeError:
        e = {}
    if e.get("type") != "result":  # killed at the time limit: no usage written, so count the tool calls it started
        return (dict(input=0, cached=0, output=0), sum('"type": "tool_start"' in x for x in lines)) if lines else None
    u = e.get("usage") or {}
    cached = u.get("cached_tokens") or 0
    return dict(input=(u.get("input_tokens") or 0) - cached, cached=cached, output=u.get("output_tokens") or 0), \
        u.get("tool_calls") or 0


def row(trial: pathlib.Path) -> dict:
    r = json.loads((trial / "result.json").read_text())
    log = trial / "agent/opencode-v2.txt"
    log = log.read_text(errors="replace") if log.exists() else ""
    out = trial / "verifier/test-stdout.txt"
    out = out.read_text(errors="replace") if out.exists() else ""
    passed, failed = (re.findall(rf"(\d+) {w}", out) for w in ("passed", "failed"))
    p, f = int(passed[-1]) if passed else 0, int(failed[-1]) if failed else 0
    traj = trial / "agent/trajectory.json"
    task = trial.name.split("__")[0]
    meta = tomllib.loads((TASKS / task / "task.toml").read_text()).get("metadata", {}) if (TASKS / task).exists() else {}
    fh = freehand(trial)
    return dict(job=trial.parent.name, task=task, difficulty=meta.get("difficulty", "-"),
                reward=((r.get("verifier_result") or {}).get("rewards") or {}).get("reward"),
                tests=f"{p}/{p + f}", agent_s=seconds(r.get("agent_execution")),
                calls=fh[1] if fh else sum(len(s.get("tool_calls") or []) for s in json.loads(traj.read_text()).get("steps", []))
                if traj.exists() else 0,
                tokens=fh[0] if fh else tokens(trial / "agent/opencode-v2.txt"),
                cost=(r.get("agent_result") or {}).get("cost_usd") or 0,
                error=(r.get("exception_info") or {}).get("exception_type", ""),
                infra="Failed to download" in out or '"message":"Transport: ECONNRESET' in log)


def main(run: str) -> None:
    trials = sorted((row(t.parent) for t in pathlib.Path(run).glob("*/*/result.json")), key=lambda x: (x["task"], x["job"]))
    latest = {x["task"]: x for x in trials}  # shortcut: a later job name sorts after the earlier one (glimmer, glimmer-r2)
    rows = sorted(latest.values(), key=lambda x: x["task"])
    earlier = [x for x in trials if latest[x["task"]] is not x]
    print("| Task | Difficulty | Result | Tests | Agent time | Tool calls | Output tokens | Cost | Note |")
    print("|---|---|---|---|---|---|---|---|---|")
    for x in rows:
        ok = {1.0: "✅ pass", 0.0: "❌ fail"}.get(x["reward"], "–")
        rerun = any(e["task"] == x["task"] for e in earlier)
        note = ", ".join(n for n in (x["error"], "infra" if x["infra"] else "", f"rerun ({x['job']})" if rerun else "") if n)
        t = f"{x['agent_s'] // 60}m {x['agent_s'] % 60:02d}s" if x["agent_s"] is not None else "–"
        print(f"| `{x['task']}` | {x['difficulty']} | {ok} | {x['tests']} | {t} | {x['calls']} | "
              f"{x['tokens']['output']:,} | ${x['cost']:.3f} | {note} |")
    tot = {k: sum(x["tokens"][k] for x in rows) for k in ("input", "cached", "output")}
    passed = sum(x["reward"] == 1.0 for x in rows)
    print(f"\n**Passed {passed}/{len(rows)}.** Agent time {sum(x['agent_s'] or 0 for x in rows) / 60:.1f} min, "
          f"{sum(x['calls'] for x in rows)} tool calls. "
          f"Cost ${sum(x['cost'] for x in trials):.2f}, every trial included.")
    print(f"Tokens: {tot['output']:,} output; input {tot['input'] + tot['cached']:,}, "
          f"of which {tot['cached']:,} read from cache.")
    for e in earlier:
        print(f"\nEarlier trial, not counted: `{e['task']}` in job `{e['job']}`: "
              f"{ {1.0: 'pass', 0.0: 'fail'}.get(e['reward'], '–') }, {e['tests']} tests, ${e['cost']:.3f}"
              f"{', ' + e['error'] if e['error'] else ''}{', infra' if e['infra'] else ''}.")


if __name__ == "__main__":
    main(sys.argv[1])
