"""Base agent and helpers. Every agent is rule-based: no network, no paid API."""

import time
from src.models import AgentResult


def is_junk(value):
    """True when an agent returned nothing usable."""
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    if isinstance(value, (list, tuple, dict, set)) and len(value) == 0:
        return True
    return False


class Agent:
    name = "agent"
    job = ""

    def run(self, *args, **kwargs) -> AgentResult:
        raise NotImplementedError

    def _wrap(self, fn, *args, **kwargs) -> AgentResult:
        start = time.perf_counter()
        try:
            out = fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001 - agents must not crash the run
            dur = (time.perf_counter() - start) * 1000.0
            return AgentResult(self.name, "error", None, str(exc), dur)
        dur = (time.perf_counter() - start) * 1000.0
        if is_junk(out):
            return AgentResult(self.name, "junk", out, "empty or unusable output", dur)
        return AgentResult(self.name, "ok", out, "", dur)
