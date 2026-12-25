"""Creative agent: adds a short headline and a friendly summary line. Rule-based (prototype, no LLM, no cloud)."""

from src.agents.base import Agent
from src.models import AgentResult


class CreativeAgent(Agent):
    name = "creative"
    job = "Add a short headline and a friendly summary line to the report."

    def run(self, report, data) -> AgentResult:
        def work(r, d):
            if not isinstance(r, str) or r.strip() == "":
                return None
            if not isinstance(d, dict) or not d:
                return None
            site = d.get("site") or "Site"
            date = d.get("date") or "today"
            n = d.get("event_count", 0)
            headline = f"Headline: {site} on {date} - {n} event(s) logged."
            friendly = f"Friendly note: a calm day at {site}; see the timeline for details."
            lines = r.splitlines()
            out = [lines[0], "", headline, friendly, ""]
            out.extend(lines[1:])
            return "\n".join(out).strip() + "\n"

        return self._wrap(work, report, data)
