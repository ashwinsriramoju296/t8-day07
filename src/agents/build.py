"""Build agent: assembles the daily site report text. Rule-based (prototype, no LLM, no cloud)."""

from src.agents.base import Agent
from src.models import AgentResult


class BuildAgent(Agent):
    name = "build"
    job = "Assemble the daily site report text from the data record and the plan."

    def run(self, data, plan) -> AgentResult:
        def work(d, p):
            if not isinstance(d, dict) or not d:
                return None
            if not isinstance(p, list) or not p:
                return None
            site = d.get("site") or "Unknown site"
            date = d.get("date") or "Unknown date"
            lines = []
            lines.append("# Daily Site Report")
            lines.append("")
            if "Header" in p:
                lines.append("## Header")
                lines.append(f"- Site: {site}")
                lines.append(f"- Date: {date}")
                if d.get("shift"):
                    lines.append(f"- Shift: {d['shift']}")
                lines.append("")
            if "Summary" in p:
                lines.append("## Summary")
                lines.append(f"{d.get('event_count', 0)} event(s) logged, {d.get('incident_count', 0)} incident(s) reported.")
                lines.append("")
            if "Events timeline" in p:
                lines.append("## Events timeline")
                for e in (d.get("events") or []):
                    lines.append(f"- {e}")
                if not (d.get("events") or []):
                    lines.append("- (none)")
                lines.append("")
            for sec in p:
                if sec.startswith("Incidents"):
                    lines.append("## Incidents")
                    incs = d.get("incidents") or []
                    if incs:
                        for i in incs:
                            lines.append(f"- {i}")
                    else:
                        lines.append("- None reported.")
                    lines.append("")
                    break
            if "Weather" in p and d.get("weather"):
                lines.append("## Weather")
                lines.append(f"- {d['weather']}")
                lines.append("")
            if "Sign-off" in p:
                lines.append("## Sign-off")
                lines.append("Prepared by the multi-agent system (rule-based).")
                lines.append("")
            return "\n".join(lines).strip() + "\n"

        return self._wrap(work, data, plan)
