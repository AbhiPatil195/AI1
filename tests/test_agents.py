"""Tests for agent implementations"""

import pytest
import asyncio
from src.agents.controller import ControllerAgent, ExecutionPlan
from src.agents.analyst import AnalystAgent
from src.agents.verifier import VerifierAgent
from src.agents.formatter import FormatterAgent
from src.memory.scratchpad import Scratchpad
from src.memory.provenance import ProvenanceStore


@pytest.fixture
def scratchpad():
    return Scratchpad()


@pytest.fixture
def provenance():
    return ProvenanceStore(log_dir="./test_logs")


@pytest.mark.asyncio
async def test_controller_planning(scratchpad, provenance):
    """Test that controller creates valid execution plans"""
    controller = ControllerAgent(scratchpad, provenance)
    
    goal = "Search for India EV policies and create a brief"
    plan = await controller.plan(goal)
    
    assert isinstance(plan, ExecutionPlan)
    assert len(plan.subtasks) > 0
    assert plan.goal == goal
    
    # Check task structure
    for task in plan.subtasks:
        assert task.id
        assert task.type
        assert task.tool
        assert isinstance(task.params, dict)


@pytest.mark.asyncio
async def test_analyst_synthesis(scratchpad, provenance):
    """Test analyst can synthesize results"""
    analyst = AnalystAgent(scratchpad, provenance)
    
    mock_results = {
        "t1": {
            "sources": [
                {
                    "title": "Test Source",
                    "content": "Test content",
                    "type": "web",
                    "url": "https://example.com"
                }
            ]
        }
    }
    
    synthesis = await analyst.synthesize(mock_results)
    
    assert synthesis.summary
    assert len(synthesis.sources) > 0
    assert synthesis.confidence >= 0.0


@pytest.mark.asyncio
async def test_verifier_verification(scratchpad, provenance):
    """Test verifier can verify synthesis"""
    verifier = VerifierAgent(scratchpad, provenance)
    analyst = AnalystAgent(scratchpad, provenance)
    
    mock_results = {"t1": {"sources": [{"title": "Test", "content": "Content", "type": "web"}]}}
    synthesis = await analyst.synthesize(mock_results)
    
    verification = await verifier.verify(synthesis)
    
    assert verification.confidence >= 0.0
    assert verification.confidence <= 1.0


def test_scratchpad_operations(scratchpad):
    """Test scratchpad store and retrieve"""
    scratchpad.add_note("Test note")
    scratchpad.store_result("task1", {"data": "value"})
    scratchpad.update_context("key", "value")
    
    assert len(scratchpad.notes) == 1
    assert scratchpad.get_result("task1") == {"data": "value"}
    assert scratchpad.get_context("key") == "value"
    
    summary = scratchpad.summary()
    assert summary["num_notes"] == 1
    assert summary["num_results"] == 1


@pytest.mark.asyncio
async def test_formatter_creates_artifact(scratchpad, provenance):
    """Test formatter creates valid artifacts"""
    formatter = FormatterAgent(scratchpad, provenance)
    analyst = AnalystAgent(scratchpad, provenance)
    verifier = VerifierAgent(scratchpad, provenance)
    
    mock_results = {"t1": {"sources": [{"title": "Test", "content": "Content", "type": "web"}]}}
    synthesis = await analyst.synthesize(mock_results)
    verification = await verifier.verify(synthesis)
    
    artifact = await formatter.format(synthesis, verification, "Test goal")
    
    assert artifact.type == "document"
    assert artifact.content
    assert artifact.format == "markdown"
