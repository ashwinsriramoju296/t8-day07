"""Planner agent: decides the report sections and order. Rule-based (this is where an LLM would sit)."""

from src.agents.base import Agent
from src.models import AgentResult


class PlannerAgent(Agent):
    name = "planner"
    job = "Choose the report sections and their order from the facts."

    RULES = [
        ("site", "Header"),
        ("date", "Header"),
        ("shift", "Summary"),
        ("events", "Events timeline"),
        ("incidents", "Incidents"),
        ("weather", "Weather"),
    ]

    def run(self, facts) -> AgentResult:
        def work(f):
            if not isinstance(f, dict) or not f:
                return None
            sections = []
            sections.append("Header")
            if f.get("shift") or f.get("events") or f.get("incidents"):
                sections.append("Summary")
            if f.get("events"):
                sections.append("Events timeline")
            if f.get("incidents"):
                sections.append("Incidents")
            else:
                sections.append("Incidents (none reported)")
            if f.get("weather"):
                sections.append("Weather")
            sections.append("Sign-off")
            out = []
            for s in sections:
                if s not in out:
                    out.append(s)
            if len(out) < 3:
                return None
            return out

        return self._wrap(work, facts)
