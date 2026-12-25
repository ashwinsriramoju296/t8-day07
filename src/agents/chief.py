"""Chief agent: final review and sign-off of the report. Rule-based (prototype, no LLM, no cloud)."""

from src.agents.base import Agent
from src.models import AgentResult


class ChiefAgent(Agent):
    name = "chief"
    job = "Final review and sign-off of the report."

    def run(self, report, observe_result) -> AgentResult:
        def work(r, o):
            if not isinstance(r, str) or r.strip() == "":
                return None
            approved = True
            notes = "Approved."
            if isinstance(o, dict) and not o.get("valid", False):
                approved = False
                notes = "Not approved: " + ", ".join(o.get("issues", []))
            final = r
            if approved and "## Sign-off" in final:
                final = final.replace(
                    "Prepared by the multi-agent system (rule-based).",
                    "Prepared by the multi-agent system (rule-based).\nApproved by Chief agent.",
                )
            return {"approved": approved, "notes": notes, "final_report": final}

        return self._wrap(work, report, observe_result)
