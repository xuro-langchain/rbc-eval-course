"""Add your evaluators' scores to the candidates' experiments: part 6 of the week 1 exercise.

    uv run --env-file .env python ../examples/score_candidates.py       In pantheon-platform/
    uv run --env-file .env python ../examples/score_candidates.py priya   The same, for the evaluators in proposed/priya/

The gate ran `main` and each candidate pull request on the certification dataset, which made one experiment for each.
An experiment that has already run can take a new score. This script runs your evaluators on the memos of each of
those experiments. Each evaluator becomes a new score column on the experiment in LangSmith, and the script prints
the same scores as one table. No agent runs, so it takes a minute or two. Run it again after you change an evaluator:
the new scores replace the earlier ones.

It uses the code and trajectory evaluators in pantheon-platform/evaluators/proposed/<your name>/ and the offline
evaluators in rbc-agents/evals/proposed/<your name>/. Your name comes from YOUR_NAME in `.env`.
"""
import collections
import importlib.util
import inspect
import json
import os
import pathlib
import re
import sys
from types import SimpleNamespace

from langsmith import Client, evaluate

sys.path.insert(0, str(pathlib.Path.cwd() / "gate"))   # The gate's modules are not a package.
DATASET = "credit-memo-certification"
BRANCHES = ["main", "fix/prompt-only", "fix/policy-in-code", "fix/output-guardrail"]


def load(path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def evaluators(name: str) -> list:
    """Your evaluators, each as a function of a memo and its reference memo that returns its scores."""
    found = []
    for path in sorted(pathlib.Path("evaluators/proposed", name).glob("*.py")):
        module = load(path)
        if not hasattr(module, "perform_eval"):
            continue   # A trajectory evaluator. trajectory_evaluators() has those.

        def code_evaluator(outputs: dict, reference_outputs: dict, perform_eval=module.perform_eval) -> list:
            return [{"key": key, "score": score} for key, score in perform_eval({"inputs": {}, "outputs": outputs}).items()]
        found.append(code_evaluator)
    for path in sorted(pathlib.Path("../rbc-agents/evals/proposed", name).glob("*.py")):
        module = load(path)
        for key, function in inspect.getmembers(module, inspect.isfunction):
            if function.__module__ == module.__name__ and list(inspect.signature(function).parameters) == ["outputs", "reference_outputs"]:
                found.append(function)
    return found


def trajectory_evaluators(name: str) -> list:
    """Your trajectory evaluators: each file in evaluators/proposed/<your name>/ that has an `evaluate(ctx)` function."""
    modules = [load(path) for path in sorted(pathlib.Path("evaluators/proposed", name).glob("*.py"))]
    return [module.evaluate for module in modules if hasattr(module, "evaluate")]


def trajectory_scores(client: Client, experiment, functions: list) -> dict[str, list[float]]:
    """Run each trajectory evaluator on each memo's tool results, and add the scores to the experiment.

    An experiment's run gives only the memo, so the tool results come from the tool runs of the same trace.
    """
    from experiments import query_runs   # The platform repository's module. main() checked that we are there.

    results = collections.defaultdict(list)
    for tool in query_runs(client, experiment.id, ["TRACE_ID", "NAME", "OUTPUTS", "START_TIME"], run_type="tool"):
        results[tool.trace_id].append((tool.start_time, {"role": "tool", "name": tool.name,
                                                         "content": json.dumps(tool.outputs or {}, ensure_ascii=False)}))
    scores: dict[str, list[float]] = {}
    for trace_id, tools in results.items():
        ctx = SimpleNamespace(trajectory={"messages": [message for _, message in sorted(tools, key=lambda pair: pair[0])]})
        for function in functions:
            returned = function(ctx)
            pairs = returned.items() if isinstance(returned, dict) else [(each["key"], each["score"]) for each in returned]
            for key, score in pairs:
                scores.setdefault(key, []).append(float(score))
                client.create_feedback(trace_id, key=key, score=float(score), trace_id=trace_id)   # The root run has the trace's ID.
    return scores


def scores_so_far(client: Client, experiment) -> list:
    """Each score that the experiment's memos have now, before this run adds its own."""
    runs = [run.id for run in client.list_runs(project_id=experiment.id, is_root=True, select=["id"])]
    return [score for start in range(0, len(runs), 50) for score in client.list_feedback(run_ids=runs[start:start + 50])]


def remove_earlier(client: Client, experiment, earlier: list, keys: list[str]) -> None:
    """Running the script again adds each score again. Remove the scores that an earlier run gave for the same keys.

    `earlier` is read before this run scores anything. A new score takes a moment to show in a listing, so a listing
    made afterwards cannot tell the two runs apart.
    """
    try:
        for score in earlier:
            if score.key in keys:
                client.delete_feedback(score.id)
    except Exception as error:
        print(f"  An earlier run's scores are still on {experiment.name}, so its column mixes both runs: {str(error)[-120:]}")


def of_branch(experiment, branch: str) -> bool:
    """Did the gate run this experiment on the branch? The gate records the branch on each experiment.

    For `main` it is also the newest certified build. When a pull request that changes only the dataset is merged,
    main's build is the one that the gate certified on that pull request, on the new version of the dataset.
    """
    recorded = experiment.metadata or {}
    return recorded.get("git_ref") == branch or (branch == "main" and recorded.get("certified") == "true")


def your_name() -> str:
    """YOUR_NAME as a slug. The .env file is read here too, because a value with a space in it does not load from --env-file."""
    value = os.environ.get("YOUR_NAME", "")
    if not value and pathlib.Path(".env").exists():
        lines = [line.split("=", 1)[1] for line in pathlib.Path(".env").read_text().splitlines() if line.startswith("YOUR_NAME=")]
        value = lines[-1].strip().strip("\"'") if lines else ""
    name = re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")
    if not name:
        sys.exit("YOUR_NAME is not set. Add a line such as YOUR_NAME=priya to .env, in rbc-agents/ and in pantheon-platform/ "
                 "(Session 0, step 5).")
    return name


def main() -> None:
    if not pathlib.Path("try_evaluator.py").exists():
        sys.exit("Run this in pantheon-platform/.")
    name = sys.argv[1] if len(sys.argv) > 1 else your_name()   # A name as the argument scores that person's evaluators.
    yours, on_trajectories = evaluators(name), trajectory_evaluators(name)
    if not yours and not on_trajectories:
        sys.exit(f"You have no evaluator yet in evaluators/proposed/{name}/ or in ../rbc-agents/evals/proposed/{name}/. "
                 "Start one with ../examples/new_evaluator.py.")
    client = Client()
    experiments = sorted(client.list_projects(reference_dataset_name=DATASET), key=lambda e: e.start_time)
    table, columns = {}, []
    for branch in BRANCHES:
        matching = [e for e in experiments if of_branch(e, branch)]
        if not matching:
            print(f"{branch}: no experiment yet. LangChain opens the pull requests after session 1.")
            continue
        experiment = matching[-1]
        columns.append(branch)
        print(f"{branch}: scoring {experiment.name}, on dataset version {(experiment.metadata or {}).get('dataset_tag')}")
        earlier = scores_so_far(client, experiment)
        scores: dict[str, list[float]] = {}
        for row in evaluate(experiment.name, evaluators=yours) if yours else []:
            for result in row["evaluation_results"]["results"]:
                if result.score is not None:
                    scores.setdefault(result.key, []).append(float(result.score))
        if on_trajectories:
            scores.update(trajectory_scores(client, experiment, on_trajectories))
        remove_earlier(client, experiment, earlier, list(scores))
        for key, values in scores.items():
            table.setdefault(key, {})[branch] = f"{sum(values) / len(values):.2f} of {len(values)}"

    if not table:
        return
    width = max(len(key) for key in table) + 2
    print("\n" + "".ljust(width) + "".join(column.ljust(24) for column in columns))
    for key, row in table.items():
        print(key.ljust(width) + "".join(row.get(column, "").ljust(24) for column in columns))
    print("\nEach cell is the mean score, and the number of memos that it covers.")
    print(f"The same scores are on each experiment in LangSmith: Datasets & Experiments, then {DATASET}.")


if __name__ == "__main__":
    main()
