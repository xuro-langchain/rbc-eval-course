# Session 3 · Results, enterprise readiness and CI/CD

Week 1, Friday. LangChain presents the reference evaluators and the candidates' scores, and then how to productionize the flow.

Today our fictional platform team takes the checks from the previous sessions and makes them a requirement. This is how a compliance flow can look in production. We follow one change to the agent from a pull request to Production: the evaluations run on it, the result decides if it can merge, and a person approves the release.

LangChain presents this session and runs each step. You follow along in LangSmith and on GitHub, and there is nothing for you to run. Feel free to test your own changes after the session, on your own branch.

Much of the session is in `pantheon-platform/`. The platform team decides which evaluations each agent has to pass, so the evaluators and the policy are defined there, and the agent's repository only calls them.

## Goals

- Compare your evaluators with the reference evaluators, and read their scores
- See how the three candidate improvements score, and which one merges
- See how the evaluations run in CI and decide what merges
- Know who can see what in production, and how a release is approved

## Prepare

Your recommendation from the exercise for session 3: which of the three pull requests you would merge, and the scores behind it.

## Agenda

### 1. The reference evaluators

For our demo, we prebuilt some evaluators that our fictional platform team uses for agent certification. We call them the reference evaluators. LangChain shows them, and we compare them with the evaluators that we built in session 2.

### 2. Reading the scores

We walk through what our fictional platform team might do when it inspects an agent's results. We look at how the current version of the agent scores on the reference evaluators, and for each score we open a memo that failed.

The experiment includes the harder requests that LangChain added to the dataset after session 2.

### 3. The candidate improvements

We walk through how to compare the candidates' results with our evaluators, and we choose which one to merge.

### 4. CI/CD

So far, we ran the evaluators by hand. Here, we look at how to make these evaluations run continuously, through CI/CD.

- The platform team adds the reference evaluators to its policy, which is the list of checks that each agent has to pass. This involves pushing changes to [`pantheon-platform/policy/policy.yaml`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/policy/policy.yaml) and [`pantheon-platform/agents/credit-memo.yaml`](https://github.com/xuro-langchain/rbc-pantheon-platform/blob/main/agents/credit-memo.yaml).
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

## Recap

- The reference evaluators are now required checks, and the gate applies them to every change.
- The gate decides if a version is acceptable. We chose between versions with the scores.
- Access depends on role and environment, and it is defined in code.
- Production needs a certified version and a person's approval.

Next: [Session 4 · Harbor and example tasks](SESSION_4_harbor_and_example_tasks.md)
