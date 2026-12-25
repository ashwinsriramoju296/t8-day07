import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents import IngestorAgent, PlannerAgent, ReporterAgent, ValidatorAgent
from src.agents.base import is_junk
from src.orchestrator import Orchestrator

OPS_NOTE = """Site: Alpha Plant
Date: 2026-12-24
Shift: day
Events:
- Boiler 3 tripped at 09:14, restarted 10:02
- Delivery of 200 tons coal at 11:30
Incidents:
- none
Weather: clear, 4C
"""


def test_ingestor_extracts_site_and_date():
    r = IngestorAgent().run(OPS_NOTE)
    assert r.status == "ok"
    assert r.output["site"] == "Alpha Plant"
    assert r.output["date"] == "2026-12-24"


def test_ingestor_extracts_events():
    r = IngestorAgent().run(OPS_NOTE)
    assert r.status == "ok"
    assert len(r.output["events"]) == 2


def test_ingestor_junk_on_empty():
    r = IngestorAgent().run("")
    assert r.status == "junk"


def test_planner_produces_sections():
    facts = IngestorAgent().run(OPS_NOTE).output
    r = PlannerAgent().run(facts)
    assert r.status == "ok"
    assert "Header" in r.output
    assert "Events timeline" in r.output
    assert "Sign-off" in r.output


def test_planner_junk_on_empty_facts():
    r = PlannerAgent().run({})
    assert r.status == "junk"


def test_reporter_contains_site_and_events():
    facts = IngestorAgent().run(OPS_NOTE).output
    plan = PlannerAgent().run(facts).output
    r = ReporterAgent().run(facts, plan)
    assert r.status == "ok"
    assert "Alpha Plant" in r.output
    assert "Boiler 3 tripped" in r.output


def test_reporter_junk_on_bad_plan():
    facts = IngestorAgent().run(OPS_NOTE).output
    r = ReporterAgent().run(facts, [])
    assert r.status == "junk"


def test_validator_passes_good_report():
    facts = IngestorAgent().run(OPS_NOTE).output
    plan = PlannerAgent().run(facts).output
    report = ReporterAgent().run(facts, plan).output
    r = ValidatorAgent().run(report, facts)
    assert r.status == "ok"
    assert r.output["valid"] is True
    assert r.output["issues"] == []


def test_validator_fails_empty_report():
    facts = IngestorAgent().run(OPS_NOTE).output
    r = ValidatorAgent().run("", facts)
    assert r.status == "ok"
    assert r.output["valid"] is False


def test_orchestrator_end_to_end():
    orch = Orchestrator(IngestorAgent(), PlannerAgent(), ReporterAgent(), ValidatorAgent())
    out = orch.run(OPS_NOTE)
    assert len(out.trace) == 4
    assert [s.agent for s in out.trace] == ["ingestor", "planner", "reporter", "validator"]
    assert out.report.strip() != ""
    assert out.validation.get("valid") is True


def test_junk_agent_flagged_and_continues():
    class JunkIngestor(IngestorAgent):
        def run(self, note_text):
            from src.models import AgentResult
            return AgentResult(self.name, "junk", None, "simulated junk")

    orch = Orchestrator(JunkIngestor(), PlannerAgent(), ReporterAgent(), ValidatorAgent())
    out = orch.run(OPS_NOTE)
    assert any("ingestor returned junk" in f for f in out.flags)
    assert len(out.trace) == 4
    assert isinstance(out.report, str)


def test_is_junk_helper():
    assert is_junk(None) is True
    assert is_junk("") is True
    assert is_junk([]) is True
    assert is_junk("hello") is False
    assert is_junk({"a": 1}) is False
