"""Orchestrator: runs the 4 agents in order, records a trace, flags junk, continues."""

from src.agents.base import is_junk
from src.models import TraceStep, RunOutcome


class Orchestrator:
    def __init__(self, ingestor, planner, reporter, validator):
        self.ingestor = ingestor
        self.planner = planner
        self.reporter = reporter
        self.validator = validator

    def _step(self, agent, job, inp_summary, result):
        out_summary = ""
        if result.status == "ok":
            if isinstance(result.output, str):
                out_summary = result.output.strip().replace("\n", " ")[:80]
            elif isinstance(result.output, list):
                out_summary = ", ".join(str(x) for x in result.output)[:80]
            elif isinstance(result.output, dict):
                out_summary = str(result.output)[:80]
            else:
                out_summary = str(result.output)[:80]
        else:
            out_summary = f"<{result.status}: {result.notes}>"
        return TraceStep(
            agent=agent.name,
            job=job,
            input_summary=inp_summary,
            output_summary=out_summary,
            status=result.status,
            notes=result.notes,
        )

    def run(self, note_text) -> RunOutcome:
        outcome = RunOutcome(report="")
        flags = []

        r1 = self.ingestor.run(note_text)
        outcome.trace.append(self._step(self.ingestor, self.ingestor.job, "ops note text", r1))
        if r1.status != "ok":
            flags.append(f"ingestor returned {r1.status}: {r1.notes}")
            facts = {}
        else:
            facts = r1.output
        outcome.facts = facts

        r2 = self.planner.run(facts)
        outcome.trace.append(self._step(self.planner, self.planner.job, "facts", r2))
        if r2.status != "ok":
            flags.append(f"planner returned {r2.status}: {r2.notes}")
            plan = []
        else:
            plan = r2.output
        outcome.plan = plan

        r3 = self.reporter.run(facts, plan)
        outcome.trace.append(self._step(self.reporter, self.reporter.job, "facts + plan", r3))
        if r3.status != "ok":
            flags.append(f"reporter returned {r3.status}: {r3.notes}")
            report = ""
        else:
            report = r3.output
        outcome.report = report

        r4 = self.validator.run(report, facts)
        outcome.trace.append(self._step(self.validator, self.validator.job, "report + facts", r4))
        if r4.status != "ok":
            flags.append(f"validator returned {r4.status}: {r4.notes}")
            validation = {"valid": False, "issues": [r4.notes]}
        else:
            validation = r4.output
        outcome.validation = validation
        if isinstance(validation, dict) and not validation.get("valid", False):
            for issue in validation.get("issues", []):
                flags.append(f"validator: {issue}")

        outcome.flags = flags
        return outcome
