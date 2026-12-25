# t8-day07: Frontier Multi-Agent (Track 8, day 7)

A small, checkable multi-agent system. Seven agents, each with one clear job. No paid API and no cloud account. Every agent is rule-based (prototype, no LLM, no cloud); the README says so plainly.

## Agents (all rule-based)

1. Research: reads an ops note and collects raw facts.
2. Data: cleans and structures the facts into a data record.
3. Model: chooses report sections and order (rule-based planner).
4. Build: assembles the daily site report.
5. Creative: adds a headline and a friendly summary line.
6. Observe: checks the report and records metrics.
7. Chief: final review and sign-off.

## Run

```bash
python3 run.py
```

This takes one short ops note and produces a daily site report. It prints the agent-by-agent trace, writes per-agent logs to logs/agent_<name>.log, writes the full trace to logs/run-full.log, and saves the report to out/daily-report.md.

## Tests

```bash
python3 -m pytest -q
```

At least 8 tests, all passing. One test per agent, including a junk-input case where the system flags it and continues.

## Handover

See docs/handover.md.

## Status

- All agents are rule-based. No fake model. No invented benchmark.
- No paid API. No cloud account.
