"""Observe agent: checks the report and records metrics. Rule-based (prototype, no LLM, no cloud)."""

from src.agents.base import Agent
from src.models import AgentResult


class ObserveAgent(Agent):
    name = "observe"
    job = "Check the report for completeness and junk tokens, and record 3 metrics."

    REQUIRED = ["# Daily Site Report", "## Header", "## Summary", "## Sign-off"]

    def run(self, report, data) -> AgentResult:
        def work(r, d):
            if not isinstance(r, str) or r.strip() == "":
                return {"valid": False, "issues": ["report is empty"], "metrics": {}}
            issues = []
            for sec in self.REQUIRED:
                if sec not in r:
                    issues.append(f"missing section: {sec}")
            if isinstance(d, dict):
                site = d.get("site")
                if site and site not in r:
                    issues.append("site name missing from report")
            if " None\n" in r or r.strip().endswith("None"):
                issues.append("possible junk token in report")
            metrics = {
                "agents_ok_target": 7,
                "flags_target": 0,
                "validation_valid": len(issues) == 0,
            }
            return {"valid": len(issues) == 0, "issues": issues, "metrics": metrics}

        return self._wrap(work, report, data)
