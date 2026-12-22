"""Freehand as a Harbor agent: `harbor run -a agents.freehand_agent:Freehand` (run-freehand.sh does it).

Freehand is built once (setup/build-freehand.sh) and mounted read-only at /opt/freehand, so no trial installs
anything. Each trial gets config/freehand-glimmer.json as $FREEHAND_HOME/config.json (the model, the provider pin and
every setting), and runs headless in the task's working directory: `freehand -p - --json`, the instruction on stdin.
Its events go to freehand.jsonl in the trial's agent log folder; the last one, `result`, has the tokens and the cost.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

from harbor.agents.base import BaseAgent
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

CONFIG = Path(__file__).resolve().parents[1] / "config" / "freehand-glimmer.json"
HOME = "/tmp/freehand-home"
BIN = "/opt/freehand/venv/bin/freehand"


def _put(text: str, path: str) -> str:
    """A shell command that writes `text` to `path` exactly (base64: no quoting to get wrong)."""
    return f"printf %s {base64.b64encode(text.encode()).decode()} | base64 -d > {path}"


class Freehand(BaseAgent):
    @staticmethod
    def name() -> str:
        return "freehand"

    def version(self) -> str | None:
        return "0.1.5"

    async def setup(self, environment: BaseEnvironment) -> None:
        r = await environment.exec(f"{BIN} --version")
        if r.return_code != 0:
            raise RuntimeError(f"Freehand is not at {BIN}: is setup/build-freehand.sh's folder mounted? {r.stderr}")

    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        log = self.environment_logs_dir
        await environment.exec(f"mkdir -p {HOME} {log} && {_put(CONFIG.read_text(), HOME + '/config.json')} && "
                               f"{_put(instruction, HOME + '/instruction.md')}")
        env = {"FREEHAND_HOME": HOME, "OPENROUTER_KEY": self._extra_env["OPENROUTER_KEY"]}
        try:
            await environment.exec(f"{BIN} -p - --json < {HOME}/instruction.md > {log}/freehand.jsonl "
                                   f"2> {log}/freehand.stderr.txt", env=env)
        finally:  # also when the task's time limit cancels the run: keep what it logged
            await self._usage(environment, context)

    async def _usage(self, environment: BaseEnvironment, context: AgentContext) -> None:
        r = await environment.exec(f"tail -n 1 {self.environment_logs_dir}/freehand.jsonl")
        try:
            event = json.loads(r.stdout or "")
        except json.JSONDecodeError:
            return
        if event.get("type") != "result":
            return
        u = event.get("usage") or {}
        context.n_input_tokens = u.get("input_tokens")
        context.n_cache_tokens = u.get("cached_tokens")
        context.n_output_tokens = u.get("output_tokens")
        context.cost_usd = u.get("cost_usd")
        context.metadata = {"status": event.get("status"), "model_calls": u.get("model_calls"),
                            "tool_calls": u.get("tool_calls")}
