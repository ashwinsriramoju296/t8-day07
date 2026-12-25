"""Model agent: decides the report sections and order. Rule-based (prototype, no LLM, no cloud). This is where an LLM would sit."""

from src.agents.base import Agent
from src.models import AgentResult


class ModelAgent(Agent):
    name = "model"
    job = "Choose the report sections and their order from the data record (rule-based)."

    def run(self, data) -> AgentResult:
        def work(d):
            if not isinstance(d, dict) or not d:
                return None
            sections = ["Header"]
            if d.get("shift") or d.get("events") or d.get("incidents"):
                sections.append("Summary")
            if d.get("events"):
                sections.append("Events timeline")
            if d.get("incidents"):
                sections.append("Incidents")
            else:
                sections.append("Incidents (none reported)")
            if d.get("weather"):
                sections.append("Weather")
            sections.append("Sign-off")
            out = []
            for s in sections:
                if s not in out:
                    out.append(s)
            if len(out) < 3:
                return None
            return out

        return self._wrap(work, data)
