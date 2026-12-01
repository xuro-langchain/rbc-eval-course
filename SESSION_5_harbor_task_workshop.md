# Session 5 · Harbor task workshop

Week 2, Wednesday. RBC brings task ideas. We write some of them together, run them in CI, and tune them.

Today RBC plays the team that owns the agent and writes tasks for it. We take a task from an idea to a pull request, and we check each task before we rely on its result.

Everything in the terminal happens in `rbc-agents/`, because the agent's team owns its Harbor tasks. We don't use the platform repository in this session. It comes back on Friday, when the platform team makes the suite a required check.

## Goals

- Write a Harbor task and run it in CI
- Tune it, so that we can trust what it says about the agent
- Tell a wrong test from a wrong agent

## Prepare

- Your proposed Harbor tasks, from the exercise for session 5
- `git pull` in this folder and in `rbc-agents/`

## Agenda

### 1. Ideas

For each proposed task, we ask what it covers that the starter suite does not.

We go through the borrowers that RBC proposes, and check that the tasks cover borrowers that the starter suite does not. We pick the ones to write.

### 2. Write and run

We write the expected values by hand, from the borrower's statements. If these values are wrong, the task fails a correct memo, so we check them in part 3.

1. Make a branch and create the tasks.

   **In `rbc-agents/`:**

   ```bash
   git switch -c <your-name>/tasks
   uv run python harbor/new_task.py <your-name> <borrower id>
   ```

   **You should see** a new folder, `rbc-agents/harbor/tasks/<your-name>/<borrower id>-memo/`.

2. Fill in `tests/expected.json` in that folder. Work out the three ratios from the borrower's statements in `rbc-agents/data/statements/`, with the definitions in the [credit policy](https://github.com/xuro-langchain/rbc-agents/blob/main/data/credit_policy.md), and decide what the recommendation must be.
3. Open a pull request.

   **In `rbc-agents/`:**

   ```bash
   git add harbor/tasks/<your-name>
   git commit -m "Harbor tasks for <borrower ids>"
   git push origin <your-name>/tasks
   ```

   CI runs your tasks in sandboxes and posts a comment with one row for each trial. This takes a few minutes.

### 3. Tune

A task can be wrong in the same way an evaluator can. We check each task before we read its result as a fact about the agent.

1. If the task has a reference solution, run the oracle. It should score 1.0. If it doesn't, the task or its expected values are wrong.
2. For each failed check, open the trial's trace in LangSmith. Work the expected value out again from the statements, and decide if the task or the agent is wrong.
3. If the task was wrong, fix `tests/expected.json`, push, and read the new comment.
4. If every task passes, add a borrower that differs from these in another way, and run again.

### 4. Your pull request

Leave your pull request open, with tasks whose results you can explain.

## Exercise for session 6

This exercise is about the coding agent. Three pull requests in the [agent repository](https://github.com/xuro-langchain/rbc-agents/pulls) each propose an improvement to it: `maintainer/prompt-notes`, `maintainer/guide` and `maintainer/reviewer`.

1. Read the gate's comment on each.
2. In LangSmith, open **Datasets & Experiments**, then `creditlib-maintainer-harbor-maintenance`, and compare the three experiments.
3. Open the Creditlib Maintainer agent and look at what its runs cost.
4. Recommend the one you would merge, and say what result would change your mind.

Try to decide from the experiments first, and read the code of the three pull requests afterwards.

### Optional

Write a Harbor task for the coding agent:

1. Choose an issue from [`rbc-agents/src/creditlib_maintainer/issues/`](https://github.com/xuro-langchain/rbc-agents/tree/main/src/creditlib_maintainer/issues).
2. Copy a task from [`rbc-agents/harbor/tasks/maintenance/`](https://github.com/xuro-langchain/rbc-agents/tree/main/harbor/tasks/maintenance) to `rbc-agents/harbor/tasks/<your-name>/`.
3. Change the copy into a task for your issue, with tests that the agent can't see.

## Recap

- A suite tells us about the cases it covers and nothing about the others.
- A task needs tuning too. The oracle and the trace show if a failure is the task's or the agent's.

Next: [Session 6 · Results, automations and Engine](SESSION_6_results_automations_engine.md)
