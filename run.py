"""Run the multi-agent system on one small task: an ops note -> daily site report."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agents import IngestorAgent, PlannerAgent, ReporterAgent, ValidatorAgent
from src.orchestrator import Orchestrator

OPS_NOTE = """Site: Alpha Plant
Date: 2026-12-24
Shift: day
Events:
- Boiler 3 tripped at 09:14, restarted 10:02
- Delivery of 200 tons coal at 11:30
- Safety walk at 14:00, no findings
Incidents:
- none
Weather: clear, 4C
"""


def main():
    orch = Orchestrator(IngestorAgent(), PlannerAgent(), ReporterAgent(), ValidatorAgent())
    outcome = orch.run(OPS_NOTE)

    print("=" * 60)
    print("MULTI-AGENT RUN (all agents are rule-based, no LLM, no cloud)")
    print("=" * 60)
    print()
    print("INPUT OPS NOTE:")
    print(OPS_NOTE)
    print("-" * 60)
    print("AGENT-BY-AGENT TRACE:")
    for step in outcome.trace:
        print(f"[{step.agent}] job: {step.job}")
        print(f"  input : {step.input_summary}")
        print(f"  output: {step.output_summary}")
        print(f"  status: {step.status}" + (f"  notes: {step.notes}" if step.notes else ""))
    print()
    print("FLAGS:", outcome.flags if outcome.flags else "none")
    print("VALIDATION:", outcome.validation)
    print("-" * 60)
    print("FINAL REPORT:")
    print(outcome.report)
    print("=" * 60)

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "run_output.txt"), "w", encoding="utf-8") as fh:
        fh.write("MULTI-AGENT RUN (all agents are rule-based, no LLM, no cloud)\n\n")
        fh.write("INPUT OPS NOTE:\n" + OPS_NOTE + "\n")
        fh.write("AGENT-BY-AGENT TRACE:\n")
        for step in outcome.trace:
            fh.write(f"[{step.agent}] job: {step.job}\n")
            fh.write(f"  input : {step.input_summary}\n")
            fh.write(f"  output: {step.output_summary}\n")
            fh.write(f"  status: {step.status}\n")
        fh.write(f"\nFLAGS: {outcome.flags if outcome.flags else 'none'}\n")
        fh.write(f"VALIDATION: {outcome.validation}\n\n")
        fh.write("FINAL REPORT:\n" + outcome.report + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
