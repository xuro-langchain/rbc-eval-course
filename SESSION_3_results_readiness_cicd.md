# Session 3 · Results, enterprise readiness and CI/CD

Week 1, Friday. LangChain presents the reference evaluators and the candidates' scores, and then how to productionize the flow.

## Goals

- Compare your evaluators with the reference evaluators, and read their scores
- See how the three candidate improvements score, and which one merges
- See how the evaluations run in CI and decide what merges
- Know who can see what in production, and how a release is approved

## Prepare

Your recommendation from the exercise for session 3: which of the three pull requests you would merge, and the scores behind it.

## Where we work

LangChain presents this session, and you follow along by reading.

| Part | Where |
|---|---|
| 1. The reference evaluators | `pantheon-platform/`, where the platform team keeps them, and LangSmith |
| 2. Reading the scores | LangSmith |
| 3. The candidate improvements | The pull requests in the agent repository on GitHub, and LangSmith |
| 4. CI/CD | `pantheon-platform/` for the policy and the gate. `rbc-agents/` for the one workflow line that calls the gate |
| 5. Enterprise readiness | LangSmith, and `pantheon-platform/terraform/` |

## Agenda

### 1. The reference evaluators

LangChain shows the evaluators that the platform team wrote for this agent, one of each kind. We compare each with what we built on Wednesday: what it checks, and where the two disagree.

### 2. Reading the scores

We read the reference evaluators' scores on the current version of the agent: what each score means, which runs fail, and why. The experiment has 111 memos: the 37 requests of the certification dataset, which now include the 21 harder ones from production, each run three times.

### 3. The candidate improvements

RBC says which pull request it would merge, and why. We then look at how the three score on the reference evaluators, and merge one.

### 4. CI/CD

How the evaluations decide what merges.

- The platform team adds the reference evaluators to the policy. We read the change in [`pantheon-platform/policy/policy.yaml`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/policy/policy.yaml) and [`pantheon-platform/agents/credit-memo.yaml`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/agents/credit-memo.yaml).
- The gate runs on every pull request, from one line in [`rbc-agents/.github/workflows/certify.yml`](https://github.com/xuro-langchain/rbc-agents/blob/main/.github/workflows/certify.yml). We read its comment on each of the three pull requests.
- A change that can't affect the agent, such as a docs edit, reuses the last result.
- After the merge, `main` deploys to Staging.

### 5. Enterprise readiness

Who can see and do what, now that scores are in.

- An Evaluator reads every trace in Staging. In Production, the same role sees runs and scores, with inputs and outputs hidden. Try it: switch the environment to **Production** and open a trace.
- Roles and access policies are code, in [`pantheon-platform/terraform/`](https://github.com/xuro-langchain/rbc-pantheon-platform/tree/main/terraform). [Who sees what](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/README.md#who-sees-what) has the table.
- A tier 1 agent needs a person's approval before Production. A Release Approver approves the certified version in the agent registry app, and CI deploys it.
- A Compliance Reviewer can open the production memos that were sampled for review, and no other production trace.
- Each required check has an alert on its production score.

## Recap

- The reference evaluators are now required checks, and the gate applies them to every change.
- The gate decides if a version is acceptable. We chose between versions with the scores.
- Access depends on role and environment, and it is defined in code.
- Production needs a certified version and a person's approval.

Next: [Session 4 · Harbor and example tasks](SESSION_4_harbor_and_example_tasks.md)
