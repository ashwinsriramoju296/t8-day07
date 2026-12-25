"""Validator agent: checks the report for completeness and flags problems. Rule-based."""

from src.agents.base import Agent
from src.models import AgentResult


class ValidatorAgent(Agent):
    name = "validator"
    job = "Check the report has required sections and no junk."

    REQUIRED = ["# Daily Site Report", "## Header", "## Summary", "## Sign-off"]

    def run(self, report, facts) -> AgentResult:
        def work(r, f):
            if not isinstance(r, str) or r.strip() == "":
                return {"valid": False, "issues": ["report is empty"]}
            issues = []
            for sec in self.REQUIRED:
                if sec not in r:
                    issues.append(f"missing section: {sec}")
            if f and isinstance(f, dict):
                site = f.get("site")
                if site and site not in r:
                    issues.append("site name missing from report")
            for bad in ("None", "null", "undefined"):
                if " None\n" in r or r.strip().endswith("None"):
                    issues.append("possible junk token in report")
                    break
            return {"valid": len(issues) == 0, "issues": issues}

        return self._wrap(work, report, facts)
