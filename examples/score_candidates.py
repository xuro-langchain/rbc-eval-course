"""Add your evaluators' scores to the candidates' experiments: the exercise for session 3.

    uv run --env-file .env python ../examples/score_candidates.py       In pantheon-platform/

The gate ran `main` and each candidate pull request on the certification dataset, which made one experiment for each.
An experiment that has already run can take a new score. This script runs your evaluators on the memos of each of
those experiments. Each evaluator becomes a new score column on the experiment in LangSmith, and the script prints
the same scores as one table. No agent runs.

It uses the code evaluators in pantheon-platform/evaluators/proposed/<your name>/ and the offline evaluators in
rbc-agents/evals/proposed/<your name>/. Your name comes from YOUR_NAME in `.env`.
"""
import importlib.util
import inspect
import os
import pathlib
import re
import sys

from langsmith import Client, evaluate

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
        def code_evaluator(outputs: dict, reference_outputs: dict, perform_eval=load(path).perform_eval) -> list:
            return [{"key": key, "score": score} for key, score in perform_eval({"inputs": {}, "outputs": outputs}).items()]
        found.append(code_evaluator)
    for path in sorted(pathlib.Path("../rbc-agents/evals/proposed", name).glob("*.py")):
        module = load(path)
        for key, function in inspect.getmembers(module, inspect.isfunction):
            if function.__module__ == module.__name__ and list(inspect.signature(function).parameters) == ["outputs", "reference_outputs"]:
                found.append(function)
    return found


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
    name = your_name()
    yours = evaluators(name)
    if not yours:
        sys.exit(f"You have no evaluator yet in evaluators/proposed/{name}/ or in ../rbc-agents/evals/proposed/{name}/. "
                 "Start one with ../examples/new_evaluator.py.")
    client = Client()
    experiments = sorted(client.list_projects(reference_dataset_name=DATASET), key=lambda e: e.start_time)
    table, columns = {}, []
    for branch in BRANCHES:
        prefix = f"credit-memo-{branch.replace('/', '-')}-"
        matching = [e for e in experiments if e.name.startswith(prefix)]
        if not matching:
            print(f"{branch}: no experiment yet. LangChain opens the pull requests after session 2.")
            continue
        experiment = matching[-1].name
        columns.append(branch)
        print(f"{branch}: scoring {experiment}")
        scores: dict[str, list[float]] = {}
        for row in evaluate(experiment, evaluators=yours):
            for result in row["evaluation_results"]["results"]:
                if result.score is not None:
                    scores.setdefault(result.key, []).append(float(result.score))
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
