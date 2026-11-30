"""Start an evaluator from a template, with your name in the right places. Session 2 uses it.

    uv run --env-file .env python ../examples/new_evaluator.py code <feedback_key>       In pantheon-platform/
    uv run --env-file .env python ../examples/new_evaluator.py trajectory <feedback_key> In pantheon-platform/
    uv run --env-file .env python ../examples/new_evaluator.py offline <feedback_key>    In rbc-agents/
    uv run --env-file .env python ../examples/new_evaluator.py propose                   In pantheon-platform/

`code` makes your branch and a code evaluator that needs no reference. `trajectory` makes one that reads what the
agent did: each tool it called and what came back. `offline` makes an evaluator that compares a memo with its
reference memo. `propose` commits your evaluators in pantheon-platform/ and pushes your branch.
Each one prints the command to run next. Your name comes from YOUR_NAME in `.env` (Session 0, step 5).
"""
import argparse
import os
import pathlib
import re
import subprocess
import sys

CODE = '''"""{key}_{name}: <say in one sentence what this checks>"""


def perform_eval(run, example=None):
    memo = (run["outputs"] or {{}}).get("structured_response") or {{}}

    # What a memo has. Use what you need, and keep each constant inside this function.
    sector = memo.get("sector")
    dscr, leverage, current_ratio = memo.get("dscr"), memo.get("leverage"), memo.get("current_ratio")
    exceptions = memo.get("policy_exceptions") or []   # Each one has "rule" and "limit".
    recommendation = memo.get("recommendation")        # "approve", "approve_with_exceptions" or "decline"
    rationale = memo.get("rationale") or ""

    passed = True   # Your check goes here.
    return {{"{key}_{name}": passed}}
'''

TRAJECTORY = '''"""{key}_{name}: <say in one sentence what this measures in what the agent did>

To run it on live traffic, paste the function into LangSmith: Online Evaluators, new code evaluator,
Enable advanced features, Threads, and Trajectory as the evaluator input.
"""


def evaluate(ctx):
    messages = ctx.trajectory["messages"]
    # Each tool result is a message with the role "tool", the tool's name, and what the tool returned.
    # The agent's tools are get_borrower, search_policy and execute, which runs its Python.
    tools = [message for message in messages if message.get("role") == "tool"]
    searches = [message for message in tools if message.get("name") == "search_policy"]
    borrower_file = " ".join(str(message.get("content", "")) for message in tools if message.get("name") == "get_borrower")

    value = len(searches)   # Your measurement goes here. A number or True/False.
    return {{"{key}_{name}": value}}
'''

OFFLINE = '''"""{key}_{name}: <say in one sentence what this compares with the reference memo>

    uv run --env-file .env python evals/proposed/{name}/{key}.py                             The newest experiment on main
    uv run --env-file .env python evals/proposed/{name}/{key}.py "<an experiment's name>"   Another experiment
"""
import sys

from langsmith import Client, evaluate


def {key}_{name}(outputs: dict, reference_outputs: dict) -> bool:
    memo = outputs.get("structured_response") or {{}}
    # The reference memo has the same fields: fiscal_year, dscr, leverage, current_ratio, recommendation.
    return memo.get("recommendation") == reference_outputs["recommendation"]   # Your comparison goes here.


if __name__ == "__main__":
    if len(sys.argv) > 1:
        experiment = sys.argv[1]
    else:
        on_main = [e for e in Client().list_projects(reference_dataset_name="credit-memo-certification") if e.name.startswith("credit-memo-main-")]
        experiment = max(on_main, key=lambda e: e.start_time).name
    results = evaluate(experiment, evaluators=[{key}_{name}])
    scores = [r.score for row in results for r in row["evaluation_results"]["results"] if r.key == "{key}_{name}"]
    print(f"{key}_{name} on {{experiment}}: {{sum(bool(s) for s in scores)}} of {{len(scores)}} runs")
'''


def stop(message: str) -> None:
    sys.exit(message)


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


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def in_repository(marker: str, folder: str) -> None:
    if not pathlib.Path(marker).exists():
        stop(f"Run this in {folder}/.")


def feedback_key(key: str) -> str:
    if not re.fullmatch(r"[a-z][a-z0-9_]*", key):
        stop(f"'{key}' is not a feedback key. Use lower-case letters, digits and underscores, such as declines_when_required.")
    return key


def write(path: pathlib.Path, text: str) -> None:
    if path.exists():
        print(f"{path} is there already. It is not changed.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(f"Created {path}")


def switch_to(branch: str) -> None:
    """Go to your branch, and make it if this is the first time."""
    if git("branch", "--show-current") != branch:
        exists = subprocess.run(["git", "rev-parse", "-q", "--verify", branch], capture_output=True).returncode == 0
        git("switch", branch) if exists else git("switch", "-c", branch)
        print(f"You are on the branch {branch}")


def code(key: str) -> None:
    in_repository("try_evaluator.py", "pantheon-platform")
    name = your_name()
    switch_to(f"{name}/evaluator")
    path = pathlib.Path("evaluators/proposed") / name / f"{key}.py"
    write(path, CODE.format(key=key, name=name))
    print(f"\n1. Open {path} and write your check.\n2. Try it on Staging runs. This writes nothing to LangSmith:\n\n"
          f"   uv run --env-file .env python try_evaluator.py {path} --project credit-memo-staging\n")


def trajectory(key: str) -> None:
    in_repository("try_evaluator.py", "pantheon-platform")
    name = your_name()
    switch_to(f"{name}/evaluator")
    path = pathlib.Path("evaluators/proposed") / name / f"{key}.py"
    write(path, TRAJECTORY.format(key=key, name=name))
    print(f"\n1. Open {path} and write your measurement.\n2. Try it on the latest Staging threads. This writes nothing to LangSmith:\n\n"
          f"   cd ../rbc-agents && uv run --env-file .env python ../examples/try_locally.py ../pantheon-platform/{path}; cd ../pantheon-platform\n\n"
          "3. To run it on live traffic, paste the function into LangSmith (Session 2 has the steps).\n")


def offline(key: str) -> None:
    in_repository("evals/evaluators.py", "rbc-agents")
    name = your_name()
    path = pathlib.Path("evals/proposed") / name / f"{key}.py"
    write(path, OFFLINE.format(key=key, name=name))
    print(f"\n1. Open {path} and write your comparison.\n2. Score the newest experiment on main with it:\n\n"
          f"   uv run --env-file .env python {path}\n")


def propose() -> None:
    in_repository("try_evaluator.py", "pantheon-platform")
    name, branch = your_name(), f"{your_name()}/evaluator"
    folder = pathlib.Path("evaluators/proposed") / name
    if not any(folder.glob("*.py")):
        stop(f"{folder}/ has no evaluator yet. Start one: uv run --env-file .env python ../examples/new_evaluator.py code <feedback_key>")
    if git("branch", "--show-current") != branch:
        stop(f"You are not on your branch. Run: git switch {branch}")
    git("add", str(folder))
    if git("diff", "--cached", "--name-only"):
        keys = ", ".join(sorted(f"{p.stem}_{name}" for p in folder.glob("*.py")))
        git("commit", "-q", "-m", f"Propose {keys}")
    git("push", "-q", "-u", "origin", branch)
    repository = re.sub(r"^.*github\.com[:/]|\.git$", "", git("remote", "get-url", "origin"))
    print(f"Pushed {branch}. Open this link, and select Create pull request:\n\n"
          f"   https://github.com/{repository}/compare/{branch}?expand=1\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("action", choices=["code", "trajectory", "offline", "propose"])
    parser.add_argument("feedback_key", nargs="?")
    args = parser.parse_args()
    if args.action == "propose":
        propose()
    elif not args.feedback_key:
        stop(f"Name the feedback key: new_evaluator.py {args.action} <feedback_key>")
    else:
        {"code": code, "trajectory": trajectory, "offline": offline}[args.action](feedback_key(args.feedback_key))
