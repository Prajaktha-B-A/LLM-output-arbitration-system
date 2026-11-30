from langgraph.graph import StateGraph, START, END

from app.graph.state import ArbitrationState
from app.graph.nodes import (
    parse_input,
    collect_critiques,
    detect_disagreements,
)
from app.schemas.critic import CriticReport, Issue
from app.schemas.verdict import FinalVerdict


# Mock factual accuracy critic
def fake_accuracy_critic(state):
    report = CriticReport(
        dimension="factual_accuracy",
        score=5,
        issues=[],
        overall_confidence=0.95,
    )
    return {"critic_reports": [report]}


# Mock logical consistency critic
def fake_logic_critic(state):
    report = CriticReport(
        dimension="logical_consistency",
        score=2,
        issues=[
            Issue(
                quote="everyone who exercises will never get sick",
                description="The conclusion is too absolute and does not logically follow.",
                severity="high",
            )
        ],
        overall_confidence=0.85,
    )
    return {"critic_reports": [report]}


# Mock completeness critic
def fake_completeness_critic(state):
    report = CriticReport(
        dimension="completeness",
        score=4,
        issues=[],
        overall_confidence=0.90,
    )
    return {"critic_reports": [report]}


# Mock adjudicator to avoid requiring Ollama or paid APIs
def fake_adjudicator(state):
    verdict = FinalVerdict(
        overall_quality_score=7,
        confidence=0.90,
        confirmed_issues=[],
        dismissed_flags=[],
        summary="The response contains a logical overgeneralization that requires correction."
    )
    return {"final_verdict": verdict}


# Build the test workflow
def create_test_graph():
    test_graph = StateGraph(ArbitrationState)

    test_graph.add_node("parse_input", parse_input)
    test_graph.add_node("accuracy_critic", fake_accuracy_critic)
    test_graph.add_node("logic_critic", fake_logic_critic)
    test_graph.add_node("completeness_critic", fake_completeness_critic)
    test_graph.add_node("collect_critiques", collect_critiques)
    test_graph.add_node("detect_disagreements", detect_disagreements)
    test_graph.add_node("adjudicator", fake_adjudicator)

    test_graph.add_edge(START, "parse_input")

    test_graph.add_edge("parse_input", "accuracy_critic")
    test_graph.add_edge("parse_input", "logic_critic")
    test_graph.add_edge("parse_input", "completeness_critic")

    test_graph.add_edge("accuracy_critic", "collect_critiques")
    test_graph.add_edge("logic_critic", "collect_critiques")
    test_graph.add_edge("completeness_critic", "collect_critiques")

    test_graph.add_edge("collect_critiques", "detect_disagreements")
    test_graph.add_edge("detect_disagreements", "adjudicator")
    test_graph.add_edge("adjudicator", END)

    return test_graph.compile()


# Automated full workflow test
def test_full_workflow():
    test_graph = create_test_graph()

    initial_state = {
        "question": "Why is exercise important?",
        "response": (
            "Exercise improves health, so everyone who exercises "
            "will never get sick."
        ),
    }

    result = test_graph.invoke(initial_state)

    assert result["question"] == "Why is exercise important?"
    assert len(result["critic_reports"]) == 3

    dimensions = {
        report.dimension for report in result["critic_reports"]
    }

    assert dimensions == {
        "factual_accuracy",
        "logical_consistency",
        "completeness",
    }

    assert "disagreements" in result
    assert result["final_verdict"].overall_quality_score == 7
    assert result["final_verdict"].confidence == 0.90
    assert result["final_verdict"].summary