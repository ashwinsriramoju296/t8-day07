# Handover pack: Track 8 day 7 multi-agent system

## 1. The 4 agents and their jobs

1. Ingestor. Reads the raw ops note and pulls out structured facts: site, date, shift, events, incidents, weather.
2. Planner. Chooses the report sections and their order from the facts. This is rule-based. An LLM would sit here in a future version.
3. Reporter. Renders the daily site report text from the facts and the plan.
4. Validator. Checks the report has the required sections and no junk.

All four agents are rule-based. There is no paid API and no cloud account. The planner slot is where an LLM would go, but today it is plain if/then rules.

## 2. Trace format an operator can read

Each run produces a trace with one line per agent, in order:

    [agent name] job: <what the agent does>
      input : <short summary of what went in>
      output: <short summary of what came out>
      status: ok | junk | error

Status meanings:

- ok: the agent returned usable output.
- junk: the agent returned empty or unusable output. The system flags it and continues.
- error: the agent raised an exception. The system flags it and continues.

The full report, the facts, the plan, the validation result, and the flags are also saved to output/run_output.txt.

## 3. The 3 numbers to watch

1. Number of agents with status "ok" per run. Target: 4 out of 4.
2. Number of flags raised per run. Target: 0.
3. Validation "valid" result. Target: True.

If any of these drifts, read the trace to find which agent changed.

## 4. What happens when one agent fails

- The orchestrator wraps every agent call in try/except.
- If an agent returns junk or raises, the orchestrator records a flag and moves to the next agent.
- Facts or plan may be empty, so later agents produce a partial report.
- The validator then reports which sections are missing.
- The run never crashes because of one bad agent. The trace shows exactly where it broke.

## 5. How to add a fifth agent in 10 steps

1. Create a new file in src/agents/, for example src/agents/summarizer.py.
2. Import Agent and AgentResult from src.agents.base and src.models.
3. Make a class that extends Agent. Set name and job.
4. Implement run(self, ...) using self._wrap so junk and errors are handled.
5. Add the class to src/agents/__init__.py.
6. Open src/orchestrator.py and add the new agent to __init__.
7. Add a new step in Orchestrator.run in the right order.
8. Record a TraceStep for the new agent.
9. Flag junk or errors from the new agent the same way as the others.
10. Add at least one pytest test in tests/test_agents.py and run pytest.

## Notes

- Run the system: python3 run.py
- Run the tests: python3 -m pytest -q
- No em dashes in this document.
