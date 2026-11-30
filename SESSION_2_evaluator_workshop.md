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
- `YOUR_NAME` in both `.env` files, from Session 0, step 5. The scripts in this session put your name on what they create

In LangSmith, name what you create `<feedback key>_<your-name>`, for example `policy_applied_priya`.

## Where we work

| Part | Where |
|---|---|
| 1. Ideas | Discussion |
| 2. Build and run: code evaluator | `pantheon-platform/`. The platform team owns the evaluators that run on real traffic, so you write and try yours there |
| 2. Build and run: trajectory evaluator | `pantheon-platform/`, then LangSmith |
| 2. Build and run: LLM judge | LangSmith |
| 2. Build and run: offline evaluator | `rbc-agents/`. The agent's team owns the offline evaluators, next to the dataset they score |
| 3. Review | LangSmith |
| 4. Align the judge | LangSmith |
| 5. Propose your evaluator | `pantheon-platform/`, then GitHub |
| Exercise for session 3 | Pull requests in the agent repository on GitHub, then `pantheon-platform/` to score them |

## Agenda

### 1. Ideas

We review the proposed evaluators and choose the ones to test.

### 2. Build and run

We build on **Staging**, where an Evaluator can read every trace. In Production the same role sees scores only.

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

A trajectory evaluator reads what the agent did: each tool it called, and what came back.

1. Open a Staging thread and choose something to measure in its trajectory. Then choose a feedback key, such as `policy_searches`, and start your evaluator from the template.

   **In `pantheon-platform/`:**

   ```bash
   uv run --env-file .env python ../examples/new_evaluator.py trajectory <feedback_key>
   ```

   **You should see** the file that the script created, and the command for step 3. As it comes, the template counts the agent's policy searches.

2. Open the file and write your measurement where the comment says.
3. Run the command that step 1 printed. It runs your function on the latest Staging threads, and it writes nothing to LangSmith.
4. To run it on live traffic, open the **Online Evaluators** tab and add a new code evaluator. Select **Enable advanced features**. Then switch the **Runs** / **Threads** toggle to **Threads**, and under **Evaluator input** choose **Trajectory**. Paste your function, and select **Create**.

Docs: [evaluate threads](https://docs.langchain.com/langsmith/advanced-code-evaluators#evaluate-threads)

**Offline evaluator, with a reference**

1. Choose a feedback key, and start your evaluator from the template.

   **In `rbc-agents/`:**

   ```bash
   uv run --env-file .env python ../examples/new_evaluator.py offline <feedback_key>
   ```

2. Open the file that the script created, and write your comparison. The function gets the memo and its reference memo.
3. Run the command that step 1 printed. It adds your score to the newest experiment on `main`, and no agent runs.

   **You should see** a line such as `<feedback_key>_<your-name> on credit-memo-main-…: 44 of 48 runs`, and a new score column on that experiment in LangSmith.

### 3. Review

We review each evaluator's results in an annotation queue.

1. In the agent's Staging environment, filter the runs by your evaluator's score, and select runs that it failed and runs that it passed.
2. Add them to the annotation queue `credit-memo: alignment review`. LangChain creates the queue before the session, and it is on the Credit Memo Agent's page.
3. Open **Annotation Queues**, then `credit-memo: alignment review`. For each run, read the memo and the evaluator's score. Set `evaluator_is_right` to 1 if the evaluator is right about this run, and to 0 if it is wrong. In the note, name the evaluator and say why.
4. For each run with a 0, change the evaluator and run it again.

This queue is for the evaluators that you made in part 2. The fair-lending judge is not reviewed here: it has its own queue, and part 4 fills it in a different way.

### 4. Align the judge

For an LLM judge, LangSmith has a flow made for this comparison. We do it together on the fair-lending judge, which LangChain made before the session and which has already scored the Staging memos. A judge that you made in part 2 aligns the same way, once it has scored enough memos to compare.

The judge has its own queue, which LangSmith made when alignment was turned on. Its name starts with `Evaluator: credit-memo-staging:fair_lending`. Runs reach it only through the judge's page, in the steps below. **Add to Annotation Queue** on the Tracing screen is for other queues, such as the one in part 3, and a run that you add there does not count towards alignment.

1. Open **Evaluators**, and then the judge `fair_lending`.
2. Under **Alignment Queue**, choose **Add To Queue**. The Staging runs open with the judge's filter applied, and a banner says **Start aligning**.
3. Choose the runs where your verdict teaches the most. Filter to the runs that the judge failed (feedback `fair_lending` is 0) and select some. Then filter to the runs that it passed (feedback `fair_lending` is 1), and select some that you would question.
4. Choose **Annotate for alignment**. This button shows only in this view. The runs go to the judge's alignment queue, and the queue opens.
5. For each run, set `fair_lending` to your own verdict: 1 if the memo follows the fair-lending rule, and 0 if it mentions a personal characteristic of an owner. Write one sentence of reasoning, and choose **Add to correction dataset**. This is the judge's reference dataset.
6. Open the judge in the Evaluator Playground and start alignment. It shows the runs where the judge and your labels disagree.
7. Change the prompt where the judge is wrong.

**Keep the queue filled**

The steps above fill the queue once. The alignment queue is an annotation queue like any other, so an automation can fill it from then on.

1. In the agent's Staging environment, open **Automations**, then **New**.
2. Filter to the runs that the judge failed.
3. Choose the action **Add to annotation queue**, and pick the judge's alignment queue.

Each new run that the judge fails now waits in the queue for your verdict, and each verdict goes to the judge's reference dataset.

Docs: [align an evaluator with human feedback](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback)

### 5. Propose your evaluator

**In `pantheon-platform/`:**

```bash
uv run --env-file .env python ../examples/new_evaluator.py propose
```

The script commits your code evaluators and pushes your branch. Open the link that it prints, and create the pull request.

## Exercise for session 3

Three pull requests in the [agent repository](https://github.com/xuro-langchain/rbc-agents/pulls) each propose a fix to the agent: `fix/prompt-only`, `fix/policy-in-code` and `fix/output-guardrail`. LangChain opens them after this session.

The gate ran each fix on the certification dataset, so each one has an experiment. You can add your evaluators' scores to experiments that have already run, and then compare the three fixes on your own checks. The script below uses each evaluator that you have as a file: code, trajectory and offline.

1. Open each pull request and read the gate's comment.
2. Add your scores to the experiments.

   **In `pantheon-platform/`:**

   ```bash
   uv run --env-file .env python ../examples/score_candidates.py
   ```

   **You should see** one table, with a row for each of your evaluators and a column for `main` and for each fix. Each experiment in LangSmith now has your scores too, as new columns: open **Datasets & Experiments**, then `credit-memo-certification`.

3. Recommend the fix you would merge, and bring the table.

Decide from the scores before you read the code.

## Recap

- An evaluator with no reference can run on production traffic.
- An annotation queue is where a person checks an evaluator's verdicts, in both directions.
- Alignment compares an LLM judge with labelled runs and shows where the prompt is wrong.
- An automation keeps the alignment queue filled, so the judge is checked against new runs.
- An evaluator reaches production through a reviewed pull request to the platform repository.

Next: [Session 3 · Results, enterprise readiness and CI/CD](SESSION_3_results_readiness_cicd.md)
