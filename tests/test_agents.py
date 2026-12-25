import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents import (
    ResearchAgent, DataAgent, ModelAgent, BuildAgent,
    CreativeAgent, ObserveAgent, ChiefAgent,
)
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


def _facts():
    return ResearchAgent().run(OPS_NOTE).output


def _data():
    return DataAgent().run(_facts()).output


def _plan():
    return ModelAgent().run(_data()).output


def test_research_extracts_site_and_date():
    r = ResearchAgent().run(OPS_NOTE)
    assert r.status == "ok"
    assert r.output["site"] == "Alpha Plant"
    assert r.output["date"] == "2026-12-24"


def test_research_junk_on_empty():
    r = ResearchAgent().run("")
    assert r.status == "junk"


def test_data_cleans_record():
    r = DataAgent().run(_facts())
    assert r.status == "ok"
    assert r.output["site"] == "Alpha Plant"
    assert r.output["event_count"] == 2
    assert r.output["incident_count"] == 0


def test_data_junk_on_empty():
    r = DataAgent().run({})
    assert r.status == "junk"


def test_model_produces_sections():
    r = ModelAgent().run(_data())
    assert r.status == "ok"
    assert "Header" in r.output
    assert "Events timeline" in r.output
    assert "Sign-off" in r.output


def test_model_junk_on_empty():
    r = ModelAgent().run({})
    assert r.status == "junk"


def test_build_contains_site_and_events():
    r = BuildAgent().run(_data(), _plan())
    assert r.status == "ok"
    assert "Alpha Plant" in r.output
    assert "Boiler 3 tripped" in r.output


def test_build_junk_on_bad_plan():
    r = BuildAgent().run(_data(), [])
    assert r.status == "junk"


def test_creative_adds_headline():
    report = BuildAgent().run(_data(), _plan()).output
    r = CreativeAgent().run(report, _data())
    assert r.status == "ok"
    assert "Headline:" in r.output


def test_creative_junk_on_empty_report():
    r = CreativeAgent().run("", _data())
    assert r.status == "junk"


def test_observe_passes_good_report():
    report = BuildAgent().run(_data(), _plan()).output
    cre = CreativeAgent().run(report, _data()).output
    r = ObserveAgent().run(cre, _data())
    assert r.status == "ok"
    assert r.output["valid"] is True
    assert r.output["issues"] == []


def test_observe_fails_empty_report():
    r = ObserveAgent().run("", _data())
    assert r.status == "ok"
    assert r.output["valid"] is False


def test_chief_approves_good_report():
    report = BuildAgent().run(_data(), _plan()).output
    cre = CreativeAgent().run(report, _data()).output
    obs = ObserveAgent().run(cre, _data()).output
    r = ChiefAgent().run(cre, obs)
    assert r.status == "ok"
    assert r.output["approved"] is True


def test_chief_junk_on_empty_report():
    r = ChiefAgent().run("", {})
    assert r.status == "junk"


def test_orchestrator_end_to_end():
    orch = Orchestrator(
        ResearchAgent(), DataAgent(), ModelAgent(), BuildAgent(),
        CreativeAgent(), ObserveAgent(), ChiefAgent(),
    )
    out = orch.run(OPS_NOTE)
    assert len(out.trace) == 7
    assert [s.agent for s in out.trace] == ["research", "data", "model", "build", "creative", "observe", "chief"]
    assert out.report.strip() != ""
    assert out.validation.get("valid") is True


def test_junk_agent_flagged_and_continues():
    class JunkResearch(ResearchAgent):
        def run(self, note_text):
            from src.models import AgentResult
            return AgentResult(self.name, "junk", None, "simulated junk")

    orch = Orchestrator(
        JunkResearch(), DataAgent(), ModelAgent(), BuildAgent(),
        CreativeAgent(), ObserveAgent(), ChiefAgent(),
    )
    out = orch.run(OPS_NOTE)
    assert any("research returned junk" in f for f in out.flags)
    assert len(out.trace) == 7
    assert isinstance(out.report, str)


def test_is_junk_helper():
    assert is_junk(None) is True
    assert is_junk("") is True
    assert is_junk([]) is True
    assert is_junk("hello") is False
    assert is_junk({"a": 1}) is False
