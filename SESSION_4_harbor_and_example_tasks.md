# Session 4 · Harbor and example tasks

Week 2, Monday. LangChain presents and RBC follows along. At the end, LangChain goes through what RBC shows on Friday, and the backup exercise.

Week 2 covers a second kind of evaluation. An agent that changes files or code can't be graded on its answer alone, so we test what it leaves behind, with Harbor.

LangChain runs each step in this session, and you follow along. Everything in the terminal this week happens in `rbc-agents/`. A Harbor task tests one agent, so the agent's team owns the tasks and keeps them next to the agent.

## Goals

- Know the three parts of a Harbor task
- See one task written and run from start to finish
- Know why a coding agent needs this kind of evaluation
- Know what `creditlib-maintainer` does, and read one trial of its suite
- Know what to show on Friday, and what the backup exercise asks for

## Prepare

`git pull` in this folder, in `rbc-agents/` and in `pantheon-platform/`. The agent repository's `main` changed on Friday.

## Agenda

### 1. Harbor

In week 1, our evaluators scored what the agent returned. Harbor scores the files that the agent leaves behind. A task has three parts:

- **Instruction**: the request to the agent
- **Environment**: the sandbox it runs in, built from the same image as production
- **Verifier**: a script that grades the files after the agent stops. The agent never sees it

The starter tasks are in [`rbc-agents/harbor/tasks/starter/`](https://github.com/xuro-langchain/rbc-agents/tree/main/harbor/tasks/starter).

### 2. A worked example

We write one task from start to finish, to see what each part is for. We run the reference solution before the agent, because a task that its own solution can't pass tells us nothing about the agent.

LangChain writes a task for one borrower and runs it.

**In `rbc-agents/`:**

```bash
uv run python harbor/new_task.py <suite> <borrower id>   # creates the task folder
harbor/run.sh <suite> oracle                             # the reference solution: every task should score 1.0
harbor/run.sh <suite>                                    # the agent
```

We then open the run in LangSmith. It is an experiment, with one row for each trial and one score for each of the verifier's checks.

The last two commands need a model key in `rbc-agents/.env`. If you have none, CI runs your tasks when you open a pull request.

### 3. The coding agent

The second half of the session is about the second agent in the agent repository, `creditlib-maintainer`.

**The agent.** `creditlib-maintainer` takes an issue that an analyst wrote and patches the bank's statement library. [Its README](https://github.com/xuro-langchain/rbc-agents/blob/main/src/creditlib_maintainer/README.md#1-what-the-agent-does) has an example issue and the steps the agent takes.

**Its Harbor suite.**

- Many different patches can fix one issue, so there is no reference patch to compare with.
- Each task in [`rbc-agents/harbor/tasks/maintenance/`](https://github.com/xuro-langchain/rbc-agents/tree/main/harbor/tasks/maintenance) is one issue.
- The task's verifier runs tests that the agent never saw, against the code that the agent leaves.
- The [README](https://github.com/xuro-langchain/rbc-agents/blob/main/src/creditlib_maintainer/README.md#the-four-checks) lists the four checks.

LangChain runs the suite.

**In `rbc-agents/`:**

```bash
harbor/run.sh maintenance
```

**One trial.** We open one trial in LangSmith. We read the issue, then the agent's last message, and then the verifier's four checks.

**The agent in LangSmith.** The agent is registered as a Coding agent. Its page lists a thread for each issue it worked on, with the cost of the thread and the pull request it produced.

## For Friday

On Friday, in session 6, RBC shows the evaluations it has set up on its own agents, and how the agents' performance is tracking. LangChain answers questions. A good demo covers:

- Which agents have evaluators, and what each evaluator checks
- How the scores are tracking, and one run that an evaluator failed
- What was hard or unclear

The backup is the [week 2 exercise](EXERCISE_WEEK_2_harbor_tasks.md), on the demo agents. LangChain goes through it at the end of this session. In short:

1. Propose Harbor tasks for the credit memo agent, for borrowers that the starter suite does not cover.
2. Write the tasks, open a pull request, and read what CI says.
3. Tune each task, so that a failure is the agent's and not the task's.
4. Compare three candidate improvements to the coding agent, and recommend one.

Session 5, on Wednesday, is with the LangSmith product team, so send LangChain your questions as they come up.

## Recap

- A Harbor task is an instruction, an environment and a verifier.
- We run the oracle first, to check that the task can be solved.
- Harbor records a run as a LangSmith experiment.
- A coding agent is graded on the code it leaves, with tests it never saw.
- The gate certifies the coding agent from the checks of its Harbor suite.

Next: your own evaluations, or the [week 2 exercise](EXERCISE_WEEK_2_harbor_tasks.md), then [Session 6 · Results, automations and Engine](SESSION_6_results_automations_engine.md) on Friday
