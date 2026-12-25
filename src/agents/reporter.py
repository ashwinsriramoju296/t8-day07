"""Reporter agent: builds the daily site report text from facts and plan. Rule-based template."""

from src.agents.base import Agent
from src.models import AgentResult


class ReporterAgent(Agent):
    name = "reporter"
    job = "Render the daily site report from facts and the plan."

    def run(self, facts, plan) -> AgentResult:
        def work(f, p):
            if not isinstance(f, dict) or not f:
                return None
            if not isinstance(p, list) or not p:
                return None
            lines = []
            site = f.get("site") or "Unknown site"
            date = f.get("date") or "Unknown date"
            lines.append("# Daily Site Report")
            lines.append("")
            if "Header" in p:
                lines.append("## Header")
                lines.append(f"- Site: {site}")
                lines.append(f"- Date: {date}")
                if f.get("shift"):
                    lines.append(f"- Shift: {f['shift']}")
                lines.append("")
            if "Summary" in p:
                lines.append("## Summary")
                n_events = len(f.get("events") or [])
                n_inc = len(f.get("incidents") or [])
                lines.append(f"{n_events} event(s) logged, {n_inc} incident(s) reported.")
                lines.append("")
            if "Events timeline" in p:
                lines.append("## Events timeline")
                for e in (f.get("events") or []):
                    lines.append(f"- {e}")
                if not (f.get("events") or []):
                    lines.append("- (none)")
                lines.append("")
            for sec in p:
                if sec.startswith("Incidents"):
                    lines.append("## Incidents")
                    incs = f.get("incidents") or []
                    if incs:
                        for i in incs:
                            lines.append(f"- {i}")
                    else:
                        lines.append("- None reported.")
                    lines.append("")
                    break
            if "Weather" in p and f.get("weather"):
                lines.append("## Weather")
                lines.append(f"- {f['weather']}")
                lines.append("")
            if "Sign-off" in p:
                lines.append("## Sign-off")
                lines.append("Prepared by the multi-agent system (rule-based).")
                lines.append("")
            return "\n".join(lines).strip() + "\n"

        return self._wrap(work, facts, plan)
