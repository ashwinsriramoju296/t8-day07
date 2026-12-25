"""Ingestor agent: turns a raw ops note into structured facts. Rule-based."""

from src.agents.base import Agent, is_junk
from src.models import AgentResult


class IngestorAgent(Agent):
    name = "ingestor"
    job = "Read the ops note and pull out structured facts (site, date, shift, events, incidents, weather)."

    def run(self, note_text) -> AgentResult:
        def work(text):
            if not isinstance(text, str) or text.strip() == "":
                return None  # junk
            facts = {
                "site": None,
                "date": None,
                "shift": None,
                "events": [],
                "incidents": [],
                "weather": None,
                "raw": text.strip(),
            }
            section = None
            for line in text.splitlines():
                s = line.strip()
                if not s:
                    continue
                low = s.lower()
                if low.startswith("site:"):
                    facts["site"] = s.split(":", 1)[1].strip()
                    continue
                if low.startswith("date:"):
                    facts["date"] = s.split(":", 1)[1].strip()
                    continue
                if low.startswith("shift:"):
                    facts["shift"] = s.split(":", 1)[1].strip()
                    continue
                if low.startswith("weather:"):
                    facts["weather"] = s.split(":", 1)[1].strip()
                    continue
                if low.startswith("events:"):
                    section = "events"
                    continue
                if low.startswith("incidents:"):
                    section = "incidents"
                    rest = s.split(":", 1)[1].strip()
                    if rest and rest.lower() not in ("none", "n/a", "-"):
                        facts["incidents"].append(rest)
                    continue
                if s.startswith("- "):
                    item = s[2:].strip()
                    if section == "events":
                        facts["events"].append(item)
                    elif section == "incidents":
                        if item.lower() not in ("none", "n/a", "-", "none reported"):
                            facts["incidents"].append(item)
                    continue
                if ":" in s and section is None:
                    k, v = s.split(":", 1)
                    facts.setdefault(k.strip().lower(), v.strip())
            if is_junk(facts["site"]) or is_junk(facts["date"]):
                return None
            if len(facts["events"]) == 0 and len(facts["incidents"]) == 0:
                if facts["weather"] is None:
                    return None
            return facts

        return self._wrap(work, note_text)
