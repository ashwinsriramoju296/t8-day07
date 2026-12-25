"""Orchestrator: runs the 7 agents in order, records a trace, flags junk, continues."""

from src.models import TraceStep, RunOutcome


class Orchestrator:
    def __init__(self, research, data, model, build, creative, observe, chief):
        self.research = research
        self.data = data
        self.model = model
        self.build = build
        self.creative = creative
        self.observe = observe
        self.chief = chief

    def _step(self, agent, job, inp_summary, result):
        out_summary = ""
        if result.status == "ok":
            if isinstance(result.output, str):
                out_summary = result.output.strip().replace("\n", " ")[:100]
            elif isinstance(result.output, list):
                out_summary = ", ".join(str(x) for x in result.output)[:100]
            elif isinstance(result.output, dict):
                out_summary = str(result.output)[:100]
            else:
                out_summary = str(result.output)[:100]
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

        r1 = self.research.run(note_text)
        outcome.trace.append(self._step(self.research, self.research.job, "ops note text", r1))
        if r1.status != "ok":
            flags.append(f"research returned {r1.status}: {r1.notes}")
            facts = {}
        else:
            facts = r1.output
        outcome.facts = facts

        r2 = self.data.run(facts)
        outcome.trace.append(self._step(self.data, self.data.job, "raw facts", r2))
        if r2.status != "ok":
            flags.append(f"data returned {r2.status}: {r2.notes}")
            data_record = {}
        else:
            data_record = r2.output
        if data_record:
            outcome.facts = data_record

        r3 = self.model.run(data_record)
        outcome.trace.append(self._step(self.model, self.model.job, "data record", r3))
        if r3.status != "ok":
            flags.append(f"model returned {r3.status}: {r3.notes}")
            plan = []
        else:
            plan = r3.output
        outcome.plan = plan

        r4 = self.build.run(data_record, plan)
        outcome.trace.append(self._step(self.build, self.build.job, "data record + plan", r4))
        if r4.status != "ok":
            flags.append(f"build returned {r4.status}: {r4.notes}")
            report = ""
        else:
            report = r4.output

        r5 = self.creative.run(report, data_record)
        outcome.trace.append(self._step(self.creative, self.creative.job, "report + data record", r5))
        if r5.status != "ok":
            flags.append(f"creative returned {r5.status}: {r5.notes}")
        else:
            report = r5.output

        r6 = self.observe.run(report, data_record)
        outcome.trace.append(self._step(self.observe, self.observe.job, "report + data record", r6))
        if r6.status != "ok":
            flags.append(f"observe returned {r6.status}: {r6.notes}")
            validation = {"valid": False, "issues": [r6.notes]}
        else:
            validation = r6.output
        outcome.validation = validation
        if isinstance(validation, dict) and not validation.get("valid", False):
            for issue in validation.get("issues", []):
                flags.append(f"observe: {issue}")

        r7 = self.chief.run(report, validation)
        outcome.trace.append(self._step(self.chief, self.chief.job, "report + observe result", r7))
        if r7.status != "ok":
            flags.append(f"chief returned {r7.status}: {r7.notes}")
            final_report = report
        else:
            res = r7.output
            final_report = res.get("final_report", report) if isinstance(res, dict) else report
            if isinstance(res, dict) and not res.get("approved", True):
                flags.append(f"chief: {res.get('notes')}")
        outcome.report = final_report

        outcome.flags = flags
        return outcome
