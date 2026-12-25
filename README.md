# t8-day07: Frontier Multi-Agent (Track 8, day 7)

A small, checkable multi-agent system. Four agents, each with one clear job. No paid API and no cloud account. The planner slot is rule-based (this is where an LLM would sit); the README says so plainly.

## Agents

1. Ingestor: reads an ops note, pulls out structured facts.
2. Planner: chooses report sections and order (rule-based).
3. Reporter: renders the daily site report.
4. Validator: checks the report for completeness and junk.

## Run

```bash
python3 run.py
```

This takes one short ops note and produces a daily site report. It prints the agent-by-agent trace and saves output to output/run_output.txt.

## Tests

```bash
python3 -m pytest -q
```

At least 8 tests, all passing. One test simulates an agent returning junk; the system flags it and continues.

## Handover

See docs/handover.md.

## Status

- All agents are rule-based. No fake model. No invented benchmark.
- No paid API. No cloud account.
