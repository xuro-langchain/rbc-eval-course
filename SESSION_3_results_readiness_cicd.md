# Session 3 · Results, enterprise readiness and CI/CD

Week 1, Friday. LangChain presents the reference evaluators and the candidates' scores, and then how to productionize the flow.

In production, an evaluation matters when it decides something. This session follows one change to the agent from a pull request to Production: the evaluations run on it, the result decides if it can merge, and a person approves the release.

## Goals

- Compare your evaluators with the reference evaluators, and read their scores
- See how the three candidate improvements score, and which one merges
- See how the evaluations run in CI and decide what merges
- Know who can see what in production, and how a release is approved

## Prepare

Your recommendation from the exercise for session 3: which of the three pull requests you would merge, and the scores behind it.

## Where we work

LangChain presents this session and runs each step. You follow along in LangSmith and on GitHub, and there is nothing for you to run. If you would like to try a change yourself afterwards, make it in your own fork, so that the shared repositories stay as they are.

Much of the session is in `pantheon-platform/`. The platform team decides which evaluations each agent has to pass, so the evaluators and the policy are defined there, and the agent's repository only calls them.

| Part | Where |
|---|---|
| 1. The reference evaluators | `pantheon-platform/`, where the platform team keeps them, and LangSmith |
| 2. Reading the scores | LangSmith |
| 3. The candidate improvements | The pull requests in the agent repository on GitHub, and LangSmith |
| 4. CI/CD | `pantheon-platform/` for the policy and the gate. `rbc-agents/` for the one workflow line that calls the gate |
| 5. Enterprise readiness | LangSmith, and `pantheon-platform/terraform/` |

## Agenda

### 1. The reference evaluators

On Wednesday, we built our own evaluators. The platform team has also written evaluators for this agent, one of each kind, and we call those the reference evaluators.

LangChain opens each one next to what we built. We look at what each one checks, and at a memo where the two give different answers.

### 2. Reading the scores

Now, we look at how the current version of the agent scores on the reference evaluators. For each score, we open a memo that failed and read why it failed.

The experiment includes the harder requests that LangChain added to the dataset after session 2.

### 3. The candidate improvements

This is where the exercise for session 3 comes in. RBC says which of the three pull requests it would merge, and why.

Then LangChain shows how the three score on the reference evaluators, and merges one of them.

### 4. CI/CD

So far, we ran the evaluators by hand. Here, we look at how the same evaluations run on each change and decide what can merge.

- The platform team adds the reference evaluators to its policy. We read the change in [`pantheon-platform/policy/policy.yaml`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/policy/policy.yaml) and [`pantheon-platform/agents/credit-memo.yaml`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/agents/credit-memo.yaml).
- The agent's repository does not contain the gate. Its CI calls the platform's gate from one line in [`rbc-agents/.github/workflows/certify.yml`](https://github.com/xuro-langchain/rbc-agents/blob/main/.github/workflows/certify.yml), so the gate runs on every pull request, under the platform's current policy. We read its comment on each of the three pull requests.
- When a change can't affect the agent, such as a docs edit, the gate reuses the last result.
- After the merge, `main` deploys to Staging.

### 5. Enterprise readiness

The scores now decide what reaches production. So, the last part is about who can see and do what.

- An Evaluator can read every trace in Staging. In Production, the same role sees the runs and their scores, and the inputs and outputs are hidden. You can try this: switch the environment to **Production** and open a trace.
- The roles and the access policies are code, in [`pantheon-platform/terraform/`](https://github.com/xuro-langchain/rbc-pantheon-platform/tree/main/terraform). [Who sees what](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/README.md#who-sees-what) has the table.
- The credit memo agent is tier 1, so a person has to approve a certified version before it goes to Production. A Release Approver approves it in the agent registry app, and CI then deploys it.
- A Compliance Reviewer can open the production memos that were sampled for review, and no other production trace.
- Each required check has an alert on its production score.

## Recap

- The reference evaluators are now required checks, and the gate applies them to every change.
- The gate decides if a version is acceptable. We chose between versions with the scores.
- Access depends on role and environment, and it is defined in code.
- Production needs a certified version and a person's approval.

Next: [Session 4 · Harbor and example tasks](SESSION_4_harbor_and_example_tasks.md)
