from langgraph.graph import StateGraph, START, END

from app.graph.state import ArbitrationState
from app.graph.nodes import (
    parse_input,
    run_accuracy_critic,
    run_logic_critic,
    run_completeness_critic,
    collect_critiques,
    detect_disagreements,
    mark_degraded_if_needed,
    check_perfect_agreement,
    create_short_circuit_verdict,
)
from app.graph.adjudicator import run_adjudicator


def route_after_perfect_agreement(state: ArbitrationState) -> str:
    if state.get("short_circuit", False):
        return "short_circuit_verdict"
    return "adjudicator"


def build_arbitration_graph():
    graph = StateGraph(ArbitrationState)

    graph.add_node("parse_input", parse_input)
    graph.add_node("accuracy_critic", run_accuracy_critic)
    graph.add_node("logic_critic", run_logic_critic)
    graph.add_node("completeness_critic", run_completeness_critic)
    graph.add_node("collect_critiques", collect_critiques)
    graph.add_node("mark_degraded", mark_degraded_if_needed)
    graph.add_node("detect_disagreements", detect_disagreements)
    graph.add_node("check_perfect_agreement", check_perfect_agreement)
    graph.add_node("short_circuit_verdict", create_short_circuit_verdict)
    graph.add_node("adjudicator", run_adjudicator)

    graph.add_edge(START, "parse_input")

    graph.add_edge("parse_input", "accuracy_critic")
    graph.add_edge("parse_input", "logic_critic")
    graph.add_edge("parse_input", "completeness_critic")

    graph.add_edge("accuracy_critic", "collect_critiques")
    graph.add_edge("logic_critic", "collect_critiques")
    graph.add_edge("completeness_critic", "collect_critiques")

    graph.add_edge("collect_critiques", "mark_degraded")
    graph.add_edge("mark_degraded", "detect_disagreements")
    graph.add_edge("detect_disagreements", "check_perfect_agreement")

    graph.add_conditional_edges(
        "check_perfect_agreement",
        route_after_perfect_agreement,
        {
            "short_circuit_verdict": "short_circuit_verdict",
            "adjudicator": "adjudicator",
        },
    )

    graph.add_edge("short_circuit_verdict", END)
    graph.add_edge("adjudicator", END)

    return graph.compile()


arbitration_graph = build_arbitration_graph()