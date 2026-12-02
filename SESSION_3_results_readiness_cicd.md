# Session 3 · Results, enterprise readiness and CI/CD

Week 1, Friday. RBC shows the evaluators it has set up on its own agents, and how the agents' performance is tracking, and LangChain answers questions. LangChain then presents the reference evaluators and the candidates' scores, and how to productionize the flow.

Today our fictional platform team takes the checks from the previous sessions and makes them a requirement. This is how a compliance flow can look in production. We follow one change to the agent from a pull request to Production: the evaluations run on it, the result decides if it can merge, and a person approves the release.

After RBC's demo, LangChain presents and runs each step. You follow along in LangSmith and on GitHub, and there is nothing for you to run. Feel free to test your own changes after the session, on your own branch.

Much of the session is in `pantheon-platform/`. The platform team decides which evaluations each agent has to pass, so the evaluators and the policy are defined there, and the agent's repository only calls them.

## Goals

- Show the evaluators you have set up on your own agents, and get answers to your questions
- See the reference evaluators for the demo agent, and read their scores
- See how the three candidate improvements score, and which one merges
- See how the evaluations run in CI and decide what merges
- Know who can see what in production, and how a release is approved
- See how an LLM judge from a file becomes a required check

## Prepare

A demo of the evaluators that you have set up on your own agents, and how the scores are tracking. If you did the [week 1 exercise](EXERCISE_WEEK_1_evaluators.md) instead, bring that: [What to show on Friday](EXERCISE_WEEK_1_evaluators.md#what-to-show-on-friday) lists what a demo covers.

## Agenda

The session starts with RBC's demo, and its main parts are CI/CD and enterprise readiness, parts 4 and 5. Parts 1 to 3 are on the demo agent. LangChain goes through them if RBC used the demo agent, or if there is time. Part 4 uses the demo agent's three pull requests as its example in either case.

### RBC's demo

RBC shows the evaluators it has set up on its own agents: which agents have them, what each one checks, and how the scores are tracking. LangChain answers questions. If RBC did the week 1 exercise instead, it shows that. If RBC has nothing to show, LangChain walks through the exercise with the answers it prepared.

### 1. The reference evaluators

For our demo, we prebuilt some evaluators that our fictional platform team uses for agent certification. We call them the reference evaluators. LangChain shows them, and we compare them with the evaluators that RBC has set up.

### 2. Reading the scores

We walk through what our fictional platform team might do when it inspects an agent's results. We look at how the current version of the agent scores on the reference evaluators, and for each score we open a memo that failed.

The experiment includes the harder requests that LangChain added to the dataset after session 1.

### 3. The candidate improvements

We walk through how to compare the candidates' results with our evaluators, and we choose which one to merge.

### 4. CI/CD

So far, we ran the evaluators by hand. Here, we look at how to make these evaluations run continuously, through CI/CD.

- The platform team adds the reference evaluators to its policy, which is the list of checks that each agent has to pass. This involves pushing changes to [`pantheon-platform/policy/policy.yaml`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/policy/policy.yaml) and [`pantheon-platform/agents/credit-memo.yaml`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/agents/credit-memo.yaml).
- The evaluators are code too. Terraform attaches each one in [`pantheon-platform/evaluators/standard/`](https://github.com/xuro-langchain/rbc-pantheon-platform/tree/main/evaluators/standard) to every agent's Staging and Production environments when the agent is registered. An agent adds a check of its own kind from `evaluators/library/` by listing it in its registration file.
- The platform team also owns the gate. The gate is the CI job that runs those checks on a change to an agent, and says if the change is certified.
- The agent's repository runs the gate from one line in [`rbc-agents/.github/workflows/certify.yml`](https://github.com/xuro-langchain/rbc-agents/blob/main/.github/workflows/certify.yml). So, every pull request to the agent is tested with the platform team's current checks.
- The gate posts its result as a comment on the pull request. We read its comment on each of the three pull requests.
- When a change can't affect the agent, such as a docs edit, the gate reuses the last result.
- After the merge, `main` deploys to Staging.

### 5. Enterprise readiness

We also explore how we can make our flow production ready through proper access control. The demo has four roles:

- Agent Owner: builds and runs the agent, and reads its traces in full.
- Evaluator: reads every trace in Staging. In Production, this role sees the runs and their scores, and the inputs and outputs are hidden. You can try this: switch the environment to **Production** and open a trace.
- Release Approver: approves a certified version for Production, in the agent registry app. The credit memo agent is tier 1, so it needs this approval, and CI then deploys it.
- Compliance Reviewer: opens the production memos that were sampled for review, and no other production trace.

The roles and the access policies are code, in [`pantheon-platform/terraform/`](https://github.com/xuro-langchain/rbc-pantheon-platform/tree/main/terraform). [Who sees what](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/README.md#who-sees-what) has the table.

Each required check also has an alert on its production score.

The agent registry app reads its scores from LangSmith. It shows each required check, and under **Production-only checks** it shows any other score that the agent has in Production. So, an evaluator that a team adds in LangSmith appears there with no change to the app.

### 6. Other kinds of evaluator as required checks

The required checks so far are code evaluators, and one judge that a team made and aligned in LangSmith. The platform repository keeps three more kinds as files, and applies them in the same way:

- LLM judges, in [`judges/`](https://github.com/xuro-langchain/rbc-pantheon-platform/tree/main/judges)
- Trajectory evaluators, in [`trajectory/`](https://github.com/xuro-langchain/rbc-pantheon-platform/tree/main/trajectory)
- Decision model evaluators, in [`decision-models/`](https://github.com/xuro-langchain/rbc-pantheon-platform/tree/main/decision-models)

Each folder has `standard/` for every agent and `library/` for the agents that list a check in their registration. A judge can also be forked for one agent.

LangChain shows one example, and does not merge it. The library has a judge named `plain_language`, which checks that a credit committee member can follow a memo's rationale. To make it a required check for the credit memo agent, the platform team makes two changes in a pull request:

1. In `judges/library/plain_language.json`, add `dataset` to `targets`, so the judge scores each experiment.
2. In `agents/credit-memo.yaml`, add `plain_language` to `soft_fail`.

After `terraform apply`, the gate's table for the credit memo agent has one more row. In our test on `main`, the row read `plain_language`, mean 0.973, against a floor of 0.95.

[`judges/README.md`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/judges/README.md) describes each kind and its file format.

## Recap

- The reference evaluators are now required checks, and the gate applies them to every change.
- The gate decides if a version is acceptable. We chose between versions with the scores.
- Access depends on role and environment, and it is defined in code.
- Production needs a certified version and a person's approval.

Next: [Session 4 · Harbor and example tasks](SESSION_4_harbor_and_example_tasks.md)
