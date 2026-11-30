# Session 2 · Evaluator workshop

Week 1, Wednesday. RBC brings evaluator ideas, and we work through them live: build, run, review and align.

## Goals

- Turn an idea into an evaluator that runs on real Staging traffic
- Review its results in an annotation queue, and fix it where it is wrong
- Align an LLM judge with a person's verdicts
- Propose an evaluator to the platform team

## Prepare

- Your proposed evaluators, from the exercise for session 2
- `git pull` in this folder, in `rbc-agents/` and in `pantheon-platform/`

Name everything you create `<feedback key>_<your-name>`, for example `policy_applied_priya`.

## Where we work

| Part | Where |
|---|---|
| 1. Ideas | Discussion |
| 2. Build and run: code evaluator | `pantheon-platform/`. The platform team owns the evaluators that run on real traffic, so you write and try yours there |
| 2. Build and run: LLM judge, trajectory evaluator | LangSmith |
| 2. Build and run: offline evaluator | `rbc-agents/`. The agent's team owns the offline evaluators, next to the dataset they score |
| 3. Review | LangSmith |
| 4. Align the judge | LangSmith |
| 5. Propose your evaluator | `pantheon-platform/`, and a pull request on GitHub |
| Exercise for session 3 | Pull requests in the agent repository on GitHub, then `pantheon-platform/` or `rbc-agents/` to score them |

## Agenda

### 1. Ideas

We go through the ideas. For each one we ask two questions: could it pass a bad memo, and could it fail a good one? We pick the ones to build.

### 2. Build and run

We build on **Staging**, where an Evaluator can read every trace. In Production the same role sees scores only.

**Code evaluator, no reference**

You write, try and propose a code evaluator in the platform repository.

1. Make a branch and a folder.

   **In `pantheon-platform/`:**

   ```bash
   git switch -c <your-name>/evaluator
   mkdir -p evaluators/proposed/<your-name>
   ```

2. Write your evaluator in `pantheon-platform/evaluators/proposed/<your-name>/<feedback_key>.py`. It needs one function, `perform_eval(run, example=None)`, that returns `{"<feedback_key>": <score>}`. The memo is in `run["outputs"]["structured_response"]`. Here is the shape:

   ```python
   def perform_eval(run, example=None):
       memo = run["outputs"]["structured_response"]
       passed = ...   # Your check goes here.
       return {"policy_applied_<your-name>": passed}
   ```

   [`examples/ratios_in_range.py`](examples/ratios_in_range.py) is a working example. Keep each constant that the function needs inside the function, as the example does: some ways of creating an evaluator send LangSmith only the function.

3. Run it on real Staging runs. The command reads runs and prints your scores, and it writes nothing to LangSmith.

   **In `pantheon-platform/`:**

   ```bash
   uv sync
   uv run --env-file .env python try_evaluator.py evaluators/proposed/<your-name>/<feedback_key>.py \
       --project credit-memo-staging
   ```

   **You should see** a mean score, and a list of the runs that failed. Open one failing run in LangSmith and check that the memo is wrong.

**LLM judge**

1. In LangSmith: **Tracing**, then **Credit Memo Agent**, switch to **Staging**.
2. Open the **Online Evaluators** tab and add an LLM-as-a-judge evaluator.
3. Write a prompt that describes a pass and a fail, and map the memo into it. [`examples/concise_rationale.md`](examples/concise_rationale.md) is a working example.
4. Save it. The judge scores each new Staging run.

Docs: [LLM-as-a-judge evaluators](https://docs.langchain.com/langsmith/online-evaluations-llm-as-judge)

**Trajectory evaluator**

1. Open a Staging thread and choose something to measure in its trajectory.
2. In the **Online Evaluators** tab, add a new code evaluator.
3. Select **Enable advanced features**. Then switch the **Runs** / **Threads** toggle to **Threads**, and under **Evaluator input** choose **Trajectory**.
4. Write an `evaluate(ctx)` function. The messages are in `ctx.trajectory["messages"]`:

   ```python
   def evaluate(ctx):
       messages = ctx.trajectory["messages"]
       value = ...   # Your measurement goes here.
       return {"<feedback_key>_<your-name>": value}
   ```

5. Select **Create**, and then **Test** when the build is done.

[`examples/tool_results.py`](examples/tool_results.py) is a working example. Docs: [evaluate threads](https://docs.langchain.com/langsmith/advanced-code-evaluators#evaluate-threads)

**Offline evaluator, with a reference**

1. Write a function like the ones in [`rbc-agents/evals/evaluators.py`](https://github.com/xuro-langchain/rbc-agents/blob/main/evals/evaluators.py): it takes `outputs` and `reference_outputs` and returns `True` or `False`.
2. Score an existing experiment with it. [`examples/fiscal_year_matches.py`](examples/fiscal_year_matches.py) shows how, and you run your copy the same way.

   **In `rbc-agents/`:**

   ```bash
   uv run --env-file .env python <your file> "<the experiment's name>"
   ```

### 3. Review

We review each evaluator's results in an annotation queue.

1. In the agent's Staging environment, filter the runs by your evaluator's score, and select runs that it failed and runs that it passed.
2. Add them to the annotation queue `session-2-review`. LangChain creates the queue before the session.
3. Open **Annotation Queues**, then `session-2-review`. For each run, read the memo and record your own verdict.
4. Where your verdict and the evaluator's differ, decide which is wrong. Change the evaluator and run it again.

### 4. Align the judge

For an LLM judge, LangSmith has a flow made for this comparison.

1. Open the fair-lending judge under **Evaluators**, and choose **Add To Queue** under **Alignment Queue**. The Staging runs open with the judge's filter applied.
2. Choose the runs where your verdict teaches the most. Filter to the runs that the judge failed and select some. Then filter to the runs that it passed, and select some that you would question.
3. Choose **Annotate for alignment**. The runs go to the judge's alignment queue.
4. In the queue, give your own verdict on each run, write one sentence of reasoning, and choose **Add to correction dataset**. This is the judge's reference dataset.
5. Open the judge in the Evaluator Playground and start alignment. It shows the runs where the judge and the labels disagree.
6. Change the prompt where the judge is wrong.

**Keep the queue filled**

The steps above fill the queue once. The alignment queue is an annotation queue like any other, so an automation can fill it from then on.

1. In the agent's Staging environment, open **Automations**, then **New**.
2. Filter to the runs that the judge failed.
3. Choose the action **Add to annotation queue**, and pick the judge's alignment queue.

Each new run that the judge fails now waits in the queue for your verdict, and each verdict goes to the judge's reference dataset.

Docs: [align an evaluator with human feedback](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback)

### 5. Propose your evaluator

Open a pull request against the platform repository with your code evaluator.

**In `pantheon-platform/`:**

```bash
git add evaluators/proposed/<your-name>
git commit -m "Propose <feedback_key>"
git push origin <your-name>/evaluator
```

Open the pull request on GitHub. In the description, say what the evaluator finds and how many Staging runs fail it. [`pantheon-platform/CONTRIBUTING.md`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/CONTRIBUTING.md) says what the platform team does with it.

## Exercise for session 3

Three pull requests in the [agent repository](https://github.com/xuro-langchain/rbc-agents/pulls) each propose an improvement to the agent: `fix/prompt-only`, `fix/policy-in-code` and `fix/output-guardrail`. LangChain opens them after this session.

1. Open each pull request and read the gate's comment. It links to that version's experiment.
2. Score the three experiments with your evaluators. An experiment is a project, so `try_evaluator.py` reads it by name.

   **In `pantheon-platform/`:**

   ```bash
   uv run --env-file .env python try_evaluator.py evaluators/proposed/<your-name>/<feedback_key>.py \
       --project "<the experiment's name>"
   ```

   For an offline evaluator, use `evaluate("<the experiment's name>", evaluators=[...])`, as in [`examples/fiscal_year_matches.py`](examples/fiscal_year_matches.py), and run it in `rbc-agents/`.
3. Recommend the one you would merge, and bring the scores behind it.

Decide from the scores before you read the code.

## Recap

- An evaluator with no reference can run on production traffic.
- An annotation queue is where a person checks an evaluator's verdicts, in both directions.
- Alignment compares an LLM judge with labelled runs and shows where the prompt is wrong.
- An automation keeps the alignment queue filled, so the judge is checked against new runs.
- An evaluator reaches production through a reviewed pull request to the platform repository.

Next: [Session 3 · Results, enterprise readiness and CI/CD](SESSION_3_results_readiness_cicd.md)
