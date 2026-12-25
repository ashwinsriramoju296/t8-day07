"""Data agent: cleans and structures raw facts into a validated data record. Rule-based (prototype, no LLM, no cloud)."""

from src.agents.base import Agent, is_junk
from src.models import AgentResult


class DataAgent(Agent):
    name = "data"
    job = "Clean and structure the raw facts into a validated data record (counts, normalized lists)."

    def run(self, facts) -> AgentResult:
        def work(f):
            if not isinstance(f, dict) or not f:
                return None
            site = f.get("site")
            date = f.get("date")
            if is_junk(site) or is_junk(date):
                return None
            events = [e for e in (f.get("events") or []) if isinstance(e, str) and e.strip()]
            incidents = [i for i in (f.get("incidents") or []) if isinstance(i, str) and i.strip()]
            record = {
                "site": site.strip() if isinstance(site, str) else site,
                "date": date.strip() if isinstance(date, str) else date,
                "shift": (f.get("shift") or "").strip() if isinstance(f.get("shift"), str) else f.get("shift"),
                "events": events,
                "incidents": incidents,
                "weather": f.get("weather"),
                "event_count": len(events),
                "incident_count": len(incidents),
            }
            if record["event_count"] == 0 and record["incident_count"] == 0 and record["weather"] is None:
                return None
            return record

        return self._wrap(work, facts)
