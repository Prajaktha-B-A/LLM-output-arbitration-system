from app.graph import workflow
from app.schemas.critic import CriticReport
from app.schemas.verdict import FinalVerdict


def make_report(dimension):
    return CriticReport(
        dimension=dimension,
        score=4,
        issues=[],
        overall_confidence=0.9,
    )


def failed_accuracy_critic(state):
    print("Simulating accuracy critic failure.")
    return {"degraded": True}


def successful_logic_critic(state):
    return {
        "critic_reports": [
            make_report("logical_consistency")
        ]
    }


def successful_completeness_critic(state):
    return {
        "critic_reports": [
            make_report("completeness")
        ]
    }


def simulated_adjudicator(state):
    print("Checking degraded adjudication.")

    assert state["degraded"] is True
    assert len(state["critic_reports"]) == 2
    assert state["short_circuit"] is False

    return {
        "final_verdict": FinalVerdict(
            overall_quality_score=7,
            confidence=0.65,
            confirmed_issues=[],
            dismissed_flags=[],
            summary=(
                "Degraded evaluation: two critics succeeded, "
                "while the accuracy critic was unavailable."
            ),
        )
    }


def main():
    original_functions = {
        "run_accuracy_critic": workflow.run_accuracy_critic,
        "run_logic_critic": workflow.run_logic_critic,
        "run_completeness_critic": workflow.run_completeness_critic,
        "run_adjudicator": workflow.run_adjudicator,
    }

    try:
        workflow.run_accuracy_critic = failed_accuracy_critic
        workflow.run_logic_critic = successful_logic_critic
        workflow.run_completeness_critic = successful_completeness_critic
        workflow.run_adjudicator = simulated_adjudicator

        graph = workflow.build_arbitration_graph()

        result = graph.invoke({
            "question": "Why is exercise important?",
            "response": "Exercise supports overall health.",
        })

        assert result["degraded"] is True
        assert len(result["critic_reports"]) == 2
        assert result["short_circuit"] is False
        assert result["final_verdict"].overall_quality_score == 7

        print("\n--- INTEGRATED DEGRADED WORKFLOW TEST ---")
        print("Successful critic reports:", len(result["critic_reports"]))
        print("Degraded mode:", result["degraded"])
        print("Short-circuit:", result["short_circuit"])
        print("Final score:", result["final_verdict"].overall_quality_score)
        print("INTEGRATED DEGRADED WORKFLOW: OK")

    finally:
        for name, function in original_functions.items():
            setattr(workflow, name, function)


if __name__ == "__main__":
    main()