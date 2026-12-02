# Session 6 · Results, automations and Engine

Week 2, Friday. RBC shows the evaluations it has set up on its own agents and how performance is tracking, and LangChain answers questions. LangChain then presents the reference tasks and the candidates' scores, how Harbor tasks run in production, and how to automate evaluation improvements.

Today our fictional platform team makes the Harbor suite a required check. Then we go through each part of the flow that runs with no person involved.

After RBC's demo, LangChain presents and runs each step. You follow along in LangSmith and on GitHub, and there is nothing for you to run. Feel free to test your own changes after the session, on your own branch.

The new policy and each automation are in `pantheon-platform/`. The platform team decides which evaluations an agent has to pass, so it also owns the rules that run them.

## Goals

- Show the evaluations you have set up on your own agents, and get answers to your questions
- See the reference Harbor tasks for the demo agents, and read their results
- See how the candidate improvements for the coding agent score on tasks they were not tuned against
- See how a Harbor suite becomes a required check
- Know what runs without a person, and what Engine adds

## Prepare

A demo of the evaluations that you have set up on your own agents, and how the scores are tracking. If you did the [week 2 exercise](EXERCISE_WEEK_2_harbor_tasks.md) instead, bring that: [What to show on Friday](EXERCISE_WEEK_2_harbor_tasks.md#what-to-show-on-friday) lists what a demo covers.

## Agenda

The session starts with RBC's demo, and its main parts are automations and Engine, parts 4 and 5. Parts 1 to 3 are on the demo agents. LangChain goes through them if RBC used the demo agents, or if there is time.

### RBC's demo

RBC shows the evaluations it has set up on its own agents, and how the scores are tracking. LangChain answers questions. If RBC did the week 2 exercise instead, it shows that. If RBC has nothing to show, LangChain walks through the exercise with the answers it prepared.

### 1. The reference tasks

For our demo, we prebuilt some Harbor tasks that our fictional platform team uses for agent certification. We call them the reference tasks. LangChain shows them, and we compare them with any tasks that RBC wrote in the exercise.

### 2. The candidate improvements

This part is about the coding agent. A version that was developed against a suite can do well on that suite for the wrong reasons. So, we also score each version on tasks that nobody tuned against.

1. **RBC's choice.** If RBC did the exercise, it says which pull request it would merge, and why.
2. **A task that was held back.** LangChain gives each version a task that was not in the suite: the finding from this week's Harbor tasks, written as an analyst's issue.
3. **A suite that nobody tuned against.** The three pull requests were developed against the `maintenance` suite. LangChain runs each version on a second suite with the same four issues and different hidden tests, and we compare the results with the first suite's.
4. **The patch.** One version merges. Its patch for that finding ships as a new version of the sandbox image, and the credit memo agent's tasks run again on it.

### 3. Harbor tasks in production

The tasks join the agent's Harbor suite, and a new policy version makes the suite a required check. From then on the gate runs it on each change.

- We read what the gate says about `main` under the new policy.
- The coding agent's patch for the finding ships as a new version of the sandbox image. The same tasks run again, and we compare the two results side by side in LangSmith.
- A Release Approver approves the new version, and CI deploys it.

### 4. Automations

Here, we go through what runs without a person, and where each part is defined. The platform repository defines most of it, and the agent repository's workflows call it.

| Automation | Trigger | Defined in |
|---|---|---|
| The gate | Each pull request, and each push to `main` | [`pantheon-platform/gate/certify.py`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/gate/certify.py), called from [`rbc-agents/.github/workflows/certify.yml`](https://github.com/xuro-langchain/rbc-agents/blob/main/.github/workflows/certify.yml) |
| Deploy to Staging | A certified change merges | [`rbc-agents/.github/workflows/certify.yml`](https://github.com/xuro-langchain/rbc-agents/blob/main/.github/workflows/certify.yml) |
| Release to Production | A person approves the certified version | [`pantheon-platform/gate/release.py`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/gate/release.py), called from [`rbc-agents/.github/workflows/release.yml`](https://github.com/xuro-langchain/rbc-agents/blob/main/.github/workflows/release.yml) |
| Review queue | A sampled production memo fails a check listed under `review` | [`pantheon-platform/terraform/review.tf`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/terraform/review.tf) |
| Alert | A required check's production score drops | [`pantheon-platform/terraform/alerts.tf`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/terraform/alerts.tf). [Alerts](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/README.md#alerts) has the thresholds |
| Drift check | Nightly: production scores against the certified scores | [`pantheon-platform/gate/drift.py`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/gate/drift.py) |

The approval before Production is the one step that needs a person. [Approval before Production](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/README.md#approval-before-production) explains who can give it.

The review queue works like the automation from the [week 1 exercise](EXERCISE_WEEK_1_evaluators.md#4-align-the-judge):

- In week 1, an automation kept the fair-lending judge's alignment queue filled.
- The review queue is the same kind of rule. It sends the runs that match a filter to an annotation queue.
- For the coding agent, no evaluator grades a patch in Production, so a person reviews each run.
- If we wanted a judge to make that check, those verdicts are the labels that we would align it with.

### 5. Engine

LangSmith Engine has read the agent's production traces since the series started, with no evaluator and no dataset. We open it and compare what it found with what we found. Engine also proposes a fix for each issue, which is one way to automate evaluation improvements.

## Recap

Each week followed the same path:

1. We found something that the required checks did not cover.
2. We wrote an evaluator or a task for it.
3. The platform made it a required check, and the gate blocked the agent.
4. An improvement passed the new check, a person approved it, and it went to Production.

The checks stay in the policy, so the gate tests for each problem on every future change.

For a coding agent, we also saw that:

- A suite that a change was developed against can overstate how good the change is.
- A held-back task and an unseen suite show how a version does on cases it was not tuned for.
