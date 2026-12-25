"""Run the 7-agent system on one small task: an ops note -> daily site report."""

import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agents import (
    ResearchAgent, DataAgent, ModelAgent, BuildAgent,
    CreativeAgent, ObserveAgent, ChiefAgent,
)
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
    base = os.path.dirname(os.path.abspath(__file__))
    logs_dir = os.path.join(base, "logs")
    out_dir = os.path.join(base, "out")
    os.makedirs(logs_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)

    orch = Orchestrator(
        ResearchAgent(), DataAgent(), ModelAgent(), BuildAgent(),
        CreativeAgent(), ObserveAgent(), ChiefAgent(),
    )
    outcome = orch.run(OPS_NOTE)

    now = datetime.now().isoformat()

    print("=" * 70)
    print("7-AGENT RUN (all agents are rule-based, prototype, no LLM, no cloud)")
    print("=" * 70)
    print()
    print("INPUT OPS NOTE:")
    print(OPS_NOTE)
    print("-" * 70)
    print("AGENT-BY-AGENT TRACE:")
    for step in outcome.trace:
        print(f"[{step.agent}] job: {step.job}")
        print(f"  input : {step.input_summary}")
        print(f"  output: {step.output_summary}")
        print(f"  status: {step.status}" + (f"  notes: {step.notes}" if step.notes else ""))
    print()
    print("FLAGS:", outcome.flags if outcome.flags else "none")
    print("VALIDATION:", outcome.validation)
    print("-" * 70)
    print("FINAL REPORT:")
    print(outcome.report)
    print("=" * 70)

    for step in outcome.trace:
        path = os.path.join(logs_dir, f"agent_{step.agent}.log")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f"timestamp: {now}\n")
            fh.write(f"agent: {step.agent}\n")
            fh.write(f"job: {step.job}\n")
            fh.write(f"input: {step.input_summary}\n")
            fh.write(f"output: {step.output_summary}\n")
            fh.write(f"status: {step.status}\n")
            if step.notes:
                fh.write(f"notes: {step.notes}\n")

    with open(os.path.join(logs_dir, "run-full.log"), "w", encoding="utf-8") as fh:
        fh.write("7-AGENT RUN (all agents are rule-based, prototype, no LLM, no cloud)\n\n")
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

    with open(os.path.join(out_dir, "daily-report.md"), "w", encoding="utf-8") as fh:
        fh.write(outcome.report)

    legacy = os.path.join(base, "output")
    os.makedirs(legacy, exist_ok=True)
    with open(os.path.join(legacy, "run_output.txt"), "w", encoding="utf-8") as fh:
        fh.write("7-AGENT RUN\n\n" + outcome.report)

    return 0


if __name__ == "__main__":
    sys.exit(main())
