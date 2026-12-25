# Handover pack: Track 8 day 7 multi-agent system

## 1. The 7 agents and their jobs

1. Research. Reads the raw ops note and collects raw facts: site, date, shift, events, incidents, weather.
2. Data. Cleans and structures the raw facts into a validated data record with counts.
3. Model. Chooses the report sections and their order from the data record. This is rule-based. An LLM would sit here in a future version.
4. Build. Assembles the daily site report text from the data record and the plan.
5. Creative. Adds a short headline and a friendly summary line to the report.
6. Observe. Checks the report for completeness and junk tokens, and records 3 metrics.
7. Chief. Final review and sign-off of the report.

All seven agents are rule-based. There is no paid API and no cloud account. The model slot is where an LLM would go, but today it is plain if/then rules.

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

The full report, the facts, the plan, the validation result, and the flags are saved to logs/run-full.log. Each agent also writes logs/agent_<name>.log. The report is saved to out/daily-report.md.

## 3. The 3 numbers to watch

1. Number of agents with status "ok" per run. Target: 7 out of 7.
2. Number of flags raised per run. Target: 0.
3. Observe "valid" result. Target: True.

If any of these drifts, read the trace to find which agent changed.

## 4. What happens when one agent fails

- The orchestrator wraps every agent call in try/except.
- If an agent returns junk or raises, the orchestrator records a flag and moves to the next agent.
- Facts or plan may be empty, so later agents produce a partial report.
- The observe agent then reports which sections are missing.
- The chief agent withholds approval if observe reports issues.
- The run never crashes because of one bad agent. The trace shows exactly where it broke.

## 5. How to add an eighth agent in 10 steps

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

## 6. FAQ: 7 thinking skills used in the design

1. Decomposition. The task is split into 7 single-job agents, one file each under src/agents/.
2. Abstraction. The Agent base class in src/agents/base.py hides junk and error handling from each agent.
3. Pattern matching. The research agent parses lines by prefix (site:, date:, events:) in src/agents/research.py.
4. Rule-based reasoning. The model agent uses plain if/then rules, no LLM, in src/agents/model.py.
5. Validation. The observe agent checks required sections and junk tokens in src/agents/observe.py.
6. Observability. The trace plus per-agent logs in logs/ show what each agent did.
7. Graceful degradation. The orchestrator flags junk and continues, so one bad agent does not stop the run.

## Notes

- Run the system: python3 run.py
- Run the tests: python3 -m pytest -q
- No em dashes in this document.
- Rule-based only. Prototype. No LLM. No cloud.
