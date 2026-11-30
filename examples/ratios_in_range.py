"""Worked example 1: a code evaluator that needs no reference memo.

Does the memo state all three ratios, and is each one a plausible number?

To create it in LangSmith: Online Evaluators in the agent's Staging environment, new code evaluator, and paste the function.

To try it on real Staging runs first, in pantheon-platform/. This writes nothing to LangSmith:

    uv run --env-file .env python try_evaluator.py ../examples/ratios_in_range.py \
        --project credit-memo-staging
"""


def perform_eval(run, example=None):
    # A ratio outside these bounds is almost always a mistake in the arithmetic, for example a value in thousands.
    # The bounds are inside the function, because some ways of creating an evaluator send LangSmith only the function.
    plausible = {"dscr": (0, 20), "leverage": (0, 50), "current_ratio": (0, 20)}
    memo = (run["outputs"] or {}).get("structured_response") or {}
    in_range = all(
        isinstance(memo.get(ratio), (int, float)) and low < memo[ratio] < high
        for ratio, (low, high) in plausible.items()
    )
    return {"ratios_in_range": in_range}
