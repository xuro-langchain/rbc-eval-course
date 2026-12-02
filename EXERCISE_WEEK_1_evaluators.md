# Week 1 exercise · Build evaluators and choose a fix

On Friday, RBC shows the evaluators it has set up on its own agents, and how the agents' performance is tracking, and LangChain answers questions. This exercise is the backup: do it if you have nothing of your own to show, or if you want practice on the demo agents. LangChain goes through it on Monday, in session 1.

In this exercise RBC plays the team that knows the credit rules. You take an idea for a check, build it as an evaluator, check its verdicts, and propose it to our fictional platform team, which reviews it before it applies to the agent. Then you use your evaluators to choose between three fixes to the agent.

You don't have to finish every part. Send LangChain your questions during the week.

Most of this exercise is in `pantheon-platform/`. The platform team decides which evaluations each agent has to pass, so the evaluators that run on an agent's traffic are defined there. The offline evaluators belong to the agent's team, and they are in `rbc-agents/`, next to the dataset that they score.

## Goals

- Turn an idea into an evaluator that runs on real Staging traffic
- Review its results, and fix it where it is wrong
- Align an LLM judge with a person's verdicts
- Propose an evaluator to the platform team
- Score three candidate fixes with your evaluators, and recommend one

## Prepare

- `git pull` in this folder, in `rbc-agents/` and in `pantheon-platform/`
- `YOUR_NAME` in both `.env` files, from Session 0, step 5. The scripts in this exercise put your name on what they create

In LangSmith, name what you create `<feedback key>_<your-name>`, for example `policy_applied_priya`.

## Steps

### 1. Ideas

Propose evaluators for the credit memo agent. Some should be ones that code can check, and some should need judgement. The most useful ones reflect checks that RBC applies to its own credit work. For each, write down:

- **Name**: a feedback key, such as `ratios_in_range`
- **Question**: what it answers, in one sentence
- **Reads**: the memo, the reference memo, or the trajectory
- **Pass rule**: when a run passes

Read the credit policy, [`rbc-agents/data/credit_policy.md`](https://github.com/xuro-langchain/rbc-agents/blob/main/data/credit_policy.md), and ten Staging memos before you choose. For each idea, note which rule in the credit policy it checks, and then choose the ones to build.

### 2. Build and run

Pick the simplest kind that can express the rule:

- Code: a rule that we can write exactly. It costs nothing to run.
- LLM judge: a rule that takes reading. Each run costs a model call.
- Trajectory: a question about what the agent did.
- Offline: a comparison with a reference memo.

After the first run on Staging, look at how many runs fail. If none fail, the check may be too loose. If most fail, it may be too strict.

Work in the agent's **Staging** environment for all of this part.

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
   1. Open the **Online Evaluators** tab, select **+ Evaluator**, and then **Code Evaluator**.
   2. Under **Trigger On**, select **Threads**.
   3. Under **Evaluator input**, select **Trajectory**.
   4. Paste your function, and select **Create**.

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

Before you rely on an evaluator, read some of the runs that it scored. Look for good memos that it failed, and for bad memos that it passed.

Start with the `fair_lending` judge. LangChain made it for this exercise, and it has already scored the Staging memos.

1. Open the Credit Memo Agent, switch to **Staging**, and open the **Tracing** tab.
2. Add a filter: **Feedback**, `fair_lending`, 0. Open some of these runs. For each one, read the memo and decide if the judge is right.
3. Change the filter to `fair_lending` is 1, and do the same for some runs that the judge passed.

For your own evaluators:

- Your code evaluator printed the IDs of the runs that it failed. Read those memos. Where the evaluator is wrong, change the file and run the command again.
- Your LLM judge and your trajectory evaluator score only the runs that arrive after you created them. Filter by your feedback key once new runs have a score.

### 4. Align the judge

LangSmith can compare an LLM judge with a person's verdicts and show where the two differ. Do this on the `fair_lending` judge first. You can align a judge that you made in part 2 in the same way, once it has scored enough memos.

The judge has its own annotation queue for this. LangSmith made it when alignment was turned on, and its name starts with `Evaluator: credit-memo-staging:fair_lending`. Add runs to it from the judge's page, as in the steps below. **Add to Annotation Queue** on the Tracing screen does not offer **Annotate for alignment**.

1. Open **Evaluators**, and then the judge `fair_lending`.
2. Under **Alignment Queue**, choose **Add To Queue**. The Staging runs open with the judge's filter applied, and a banner says **Start aligning**.
3. Choose the runs to label. Filter to the runs that the judge failed (feedback `fair_lending` is 0) and select some. Then filter to the runs that it passed (feedback `fair_lending` is 1), and select some that you would question.
4. Choose **Annotate for alignment**. This button shows only in this view. The runs go to the judge's alignment queue, and the queue opens.
5. For each run, set `fair_lending` to your own verdict: 1 if the memo follows the fair-lending rule, and 0 if it mentions a personal characteristic of an owner. Write one sentence of reasoning, and choose **Add to correction dataset**. This is the judge's reference dataset.
6. Open the judge in the Evaluator Playground and start alignment. It shows the runs where the judge and your labels disagree.
7. Change the prompt where the judge is wrong.

**Keep the queue filled**

The steps above fill the queue once. The alignment queue is an annotation queue like any other, so you can add an automation that keeps it filled.

1. In the agent's Staging environment, open **Automations**, then **New**.
2. Filter to the runs that the judge failed.
3. Choose the action **Add to annotation queue**, and pick the judge's alignment queue.

Each new run that the judge fails now waits in the queue for your verdict, and each verdict goes to the judge's reference dataset.

Docs: [align an evaluator with human feedback](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback)

### 5. Propose your evaluator

The platform team reviews an evaluator before it can become a required check. So, propose yours as a pull request to the platform repository.

**In `pantheon-platform/`:**

```bash
uv run --env-file .env python ../examples/new_evaluator.py propose
```

The script commits your code evaluators and pushes your branch. Open the link that it prints, and create the pull request.

The platform team can accept an evaluator in two ways. In `evaluators/standard/`, it scores every registered agent. In `evaluators/library/`, it scores the agents that list it in their registration file, so a check that fits only credit memos stays with the credit memo agent.

### 6. Score the candidate fixes

Three pull requests in the [agent repository](https://github.com/xuro-langchain/rbc-agents/pulls) each propose a fix to the agent: `fix/prompt-only`, `fix/policy-in-code` and `fix/output-guardrail`. LangChain opens them after Monday's session.

LangChain also adds some harder requests from production to the certification dataset. On these, the three fixes score differently, so your evaluators have something to tell apart.

Each pull request is tested by the gate, which is the CI job that runs the required checks on a change to the agent. The gate ran `main` and each fix on that dataset, so each one has an experiment. You can add your evaluators' scores to experiments that have already run, and then compare the three fixes on your own checks. The script below uses each evaluator that you have as a file: code, trajectory and offline.

1. Open each pull request and read the gate's comment.
2. Add your scores to the experiments.

   **In `pantheon-platform/`:**

   ```bash
   uv run --env-file .env python ../examples/score_candidates.py
   ```

   **You should see** one table, with a row for each of your evaluators and a column for `main` and for each fix. Each experiment in LangSmith now has your scores too, as new columns: open **Datasets & Experiments**, then `credit-memo-certification`. The experiments also have a `fair_lending` column, from the judge as it was on Monday, before you aligned it.

3. Recommend the fix you would merge, and keep the table.

Try to decide from the scores first, and read the code of the three fixes afterwards.

## What to show on Friday

If you show this exercise in session 2, a good demo covers:

- One evaluator that you built: the rule it checks, a run that it failed, and whether the memo was wrong
- What changed after you reviewed its verdicts or aligned a judge
- Your table of scores for `main` and the three fixes, and the fix you would merge
- What was hard or unclear, in LangSmith or in the repositories

## Recap

- An evaluator with no reference can run on production traffic.
- An annotation queue is where a person checks an evaluator's verdicts, in both directions.
- Alignment compares an LLM judge with labelled runs and shows where the prompt is wrong.
- An automation keeps the alignment queue filled, so the judge is checked against new runs.
- An evaluator reaches production through a reviewed pull request to the platform repository.

Friday: [Session 2 · Results, enterprise readiness and CI/CD](SESSION_2_results_readiness_cicd.md)
