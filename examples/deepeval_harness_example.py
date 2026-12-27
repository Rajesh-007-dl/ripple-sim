"""Minimal reference example showing how DeepEval metrics are configured.

Uses public DeepEval APIs conceptually matching docs/benchmark-methodology.md.
Requires `pip install deepeval` and your own `OPENAI_API_KEY` to execute live.
Contains no production prompts, internal endpoints, or credentials.
"""

from __future__ import annotations

import os
from typing import Any

from examples.schemas import EvaluationScores


def evaluate_report_example(
    scenario_prompt: str,
    generated_report: str,
    reference_context: str,
    judge_model_name: str = "gpt-4o-mini",
) -> dict[str, Any]:
    """Run Correctness, Answer Relevancy, and Faithfulness via DeepEval."""
    try:
        from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, GEval
        from deepeval.models import GPTModel
        from deepeval.test_case import LLMTestCase, LLMTestCaseParams
    except ImportError as exc:
        raise RuntimeError(
            "DeepEval is optional for this case-study repo. "
            "Install it with `pip install deepeval` to run this example."
        ) from exc

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Set OPENAI_API_KEY in your environment before running live evaluation.")

    judge = GPTModel(model=judge_model_name, api_key=api_key)
    test_case = LLMTestCase(
        input=scenario_prompt,
        actual_output=generated_report,
        expected_output=reference_context,
        retrieval_context=[reference_context],
    )

    correctness = GEval(
        name="Correctness",
        model=judge,
        evaluation_steps=[
            "Check whether facts in 'actual output' contradict 'expected output'.",
            "Penalize omission of key stakeholders, constraints, or causal links.",
            "Tolerate phrasing and analytical framing differences.",
        ],
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
    )
    relevancy = AnswerRelevancyMetric(model=judge)
    faithfulness = FaithfulnessMetric(model=judge)

    scores = EvaluationScores(
        correctness=float(correctness.measure(test_case)),
        answer_relevancy=float(relevancy.measure(test_case)),
        faithfulness=float(faithfulness.measure(test_case)),
    )
    scores.validate()

    return {
        "scores": scores,
        "reasons": {
            "correctness": correctness.reason,
            "answer_relevancy": relevancy.reason,
            "faithfulness": faithfulness.reason,
        },
    }
