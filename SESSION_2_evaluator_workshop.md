# Session 2 · Evaluator workshop

Week 1, Wednesday. RBC brings evaluator ideas. We build them together, run them on Staging traffic, review what they score, and align one LLM judge.

Today RBC plays the team that knows the credit rules. We take an idea for a check, build it as an evaluator, check its verdicts, and propose it to our fictional platform team, which reviews it before it applies to the agent.

Most of this session is in `pantheon-platform/`. The platform team decides which evaluations each agent has to pass, so the evaluators that run on an agent's traffic are defined there. The offline evaluators belong to the agent's team, and they are in `rbc-agents/`, next to the dataset that they score.

## Goals

- Turn an idea into an evaluator that runs on real Staging traffic
- Review its results, and fix it where it is wrong
- Align an LLM judge with a person's verdicts
- Propose an evaluator to the platform team

## Prepare

- Your proposed evaluators, from the exercise for session 2
- `git pull` in this folder, in `rbc-agents/` and in `pantheon-platform/`
- `YOUR_NAME` in both `.env` files, from Session 0, step 5. The scripts in this session put your name on what they create

In LangSmith, name what you create `<feedback key>_<your-name>`, for example `policy_applied_priya`.

## Agenda

### 1. Ideas

We go through the evaluators that RBC proposed in the exercise for session 2. For each one, we look at which rule in the credit policy it checks, and then we choose the ones to build.

### 2. Build and run

We pick the simplest kind that can express the rule:

- Code: a rule that we can write exactly. It costs nothing to run.
- LLM judge: a rule that takes reading. Each run costs a model call.
- Trajectory: a question about what the agent did.
- Offline: a comparison with a reference memo.

After the first run on Staging, we look at how many runs fail. If none fail, the check may be too loose. If most fail, it may be too strict.

We work in the agent's **Staging** environment for all of this part.

**Code evaluator, no reference**

1. Choose a feedback key, such as `declines_when_required`, and start your evaluator from the template.

   **In `pantheon-platform/`:**

   ```bash
   uv sync
   uv run --env-file .env python ../examples/new_evaluator.py code <feedback_key>
   ```

   **You should see** the name of your branch, the file that the script created, and the command for step 3.

2. Open the file and write your check where the comment says. The lines above it read each field of the memo for you.
3. Run the command that step 1 printed. It runs your check on real Staging runs, and it writes nothing to LangSmith.

   **You should see** a mean score, and a list of the runs that failed. Open one failing run in LangSmith and check that the memo is wrong.

**LLM judge**

1. In LangSmith: **Tracing**, then **Credit Memo Agent**, switch to **Staging**.
2. Open the **Online Evaluators** tab and add an LLM-as-a-judge evaluator.
3. Write a prompt that describes a pass and a fail, and map the memo into it. [`examples/concise_rationale.md`](examples/concise_rationale.md) is a working example.
4. Save it. The judge scores each new Staging run.

Docs: [LLM-as-a-judge evaluators](https://docs.langchain.com/langsmith/online-evaluations-llm-as-judge)

**Trajectory evaluator**

A trajectory evaluator reads each tool that the agent called and what came back. It can tell apart two versions of an agent that write the same memo.

1. Open a Staging thread and choose something to measure in its trajectory. Then choose a feedback key, such as `policy_searches`, and start your evaluator from the template.

   **In `pantheon-platform/`:**

   ```bash
   uv run --env-file .env python ../examples/new_evaluator.py trajectory <feedback_key>
   ```

   **You should see** the file that the script created, and the command for step 3. As it comes, the template counts the agent's policy searches.

2. Open the file and write your measurement where the comment says.
3. Run the command that step 1 printed. It runs your function on the latest Staging threads, and it writes nothing to LangSmith.
4. To run it on live traffic, add it in LangSmith:
   1. Open the **Online Evaluators** tab and add a new code evaluator.
   2. Select **Enable advanced features**.
   3. Switch the **Runs** / **Threads** toggle to **Threads**.
   4. Under **Evaluator input**, choose **Trajectory**.
   5. Paste your function, and select **Create**.

Docs: [evaluate threads](https://docs.langchain.com/langsmith/advanced-code-evaluators#evaluate-threads)

**Offline evaluator, with a reference**

This kind belongs to the agent's team, and it scores experiments.

1. Choose a feedback key, and start your evaluator from the template.

   **In `rbc-agents/`:**

   ```bash
   uv run --env-file .env python ../examples/new_evaluator.py offline <feedback_key>
   ```

2. Open the file that the script created, and write your comparison. The function gets the memo and its reference memo.
3. Run the command that step 1 printed. It adds your score to the newest experiment on `main`, and no agent runs.

   **You should see** a line such as `<feedback_key>_<your-name> on credit-memo-main-…: 44 of 48 runs`, and a new score column on that experiment in LangSmith.

### 3. Review

Before we rely on an evaluator, we read some of the runs that it scored. We look for good memos that it failed, and for bad memos that it passed.

We do this together on the `fair_lending` judge, which has already scored the Staging memos.

1. Open the Credit Memo Agent, switch to **Staging**, and open the **Tracing** tab.
2. Add a filter: **Feedback**, `fair_lending`, 0. Open some of these runs. For each one, read the memo and decide if the judge is right.
3. Change the filter to `fair_lending` is 1, and do the same for some runs that the judge passed.

For your own evaluators:

- Your code evaluator printed the IDs of the runs that it failed. Read those memos. Where the evaluator is wrong, change the file and run the command again.
- Your LLM judge and your trajectory evaluator score only the runs that arrive after you created them. Filter by your feedback key once new runs have a score.

### 4. Align the judge

LangSmith can compare an LLM judge with a person's verdicts and show where the two differ. We do this together on the `fair_lending` judge. LangChain made it before the session, and it has already scored the Staging memos. You can align a judge that you made in part 2 in the same way, once it has scored enough memos.

The judge has its own annotation queue for this. LangSmith made it when alignment was turned on, and its name starts with `Evaluator: credit-memo-staging:fair_lending`. We add runs to it from the judge's page, as in the steps below. **Add to Annotation Queue** on the Tracing screen does not offer **Annotate for alignment**.

1. Open **Evaluators**, and then the judge `fair_lending`.
2. Under **Alignment Queue**, choose **Add To Queue**. The Staging runs open with the judge's filter applied, and a banner says **Start aligning**.
3. Choose the runs to label. Filter to the runs that the judge failed (feedback `fair_lending` is 0) and select some. Then filter to the runs that it passed (feedback `fair_lending` is 1), and select some that you would question.
4. Choose **Annotate for alignment**. This button shows only in this view. The runs go to the judge's alignment queue, and the queue opens.
5. For each run, set `fair_lending` to your own verdict: 1 if the memo follows the fair-lending rule, and 0 if it mentions a personal characteristic of an owner. Write one sentence of reasoning, and choose **Add to correction dataset**. This is the judge's reference dataset.
6. Open the judge in the Evaluator Playground and start alignment. It shows the runs where the judge and your labels disagree.
7. Change the prompt where the judge is wrong.

**Keep the queue filled**

The steps above fill the queue once. The alignment queue is an annotation queue like any other, so we can add an automation that keeps it filled.

1. In the agent's Staging environment, open **Automations**, then **New**.
2. Filter to the runs that the judge failed.
3. Choose the action **Add to annotation queue**, and pick the judge's alignment queue.

Each new run that the judge fails now waits in the queue for your verdict, and each verdict goes to the judge's reference dataset.

Docs: [align an evaluator with human feedback](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback)

### 5. Propose your evaluator

The platform team reviews an evaluator before it can become a required check. So, we propose ours as a pull request to the platform repository.

**In `pantheon-platform/`:**

```bash
uv run --env-file .env python ../examples/new_evaluator.py propose
```

The script commits your code evaluators and pushes your branch. Open the link that it prints, and create the pull request.

## Exercise for session 3

Three pull requests in the [agent repository](https://github.com/xuro-langchain/rbc-agents/pulls) each propose a fix to the agent: `fix/prompt-only`, `fix/policy-in-code` and `fix/output-guardrail`. LangChain opens them after this session.

LangChain also adds some harder requests from production to the certification dataset. On these, the three fixes score differently, so your evaluators have something to tell apart.

Each pull request is tested by the gate, which is the CI job that runs the required checks on a change to the agent. The gate ran `main` and each fix on that dataset, so each one has an experiment. You can add your evaluators' scores to experiments that have already run, and then compare the three fixes on your own checks. The script below uses each evaluator that you have as a file: code, trajectory and offline.

1. Open each pull request and read the gate's comment.
2. Add your scores to the experiments.

   **In `pantheon-platform/`:**

   ```bash
   uv run --env-file .env python ../examples/score_candidates.py
   ```

   **You should see** one table, with a row for each of your evaluators and a column for `main` and for each fix. Each experiment in LangSmith now has your scores too, as new columns: open **Datasets & Experiments**, then `credit-memo-certification`. The experiments also have a `fair_lending` column, from the judge that we aligned in part 4.

3. Recommend the fix you would merge, and bring the table.

Try to decide from the scores first, and read the code of the three fixes afterwards.

## Recap

- An evaluator with no reference can run on production traffic.
- An annotation queue is where a person checks an evaluator's verdicts, in both directions.
- Alignment compares an LLM judge with labelled runs and shows where the prompt is wrong.
- An automation keeps the alignment queue filled, so the judge is checked against new runs.
- An evaluator reaches production through a reviewed pull request to the platform repository.

Next: [Session 3 · Results, enterprise readiness and CI/CD](SESSION_3_results_readiness_cicd.md)
