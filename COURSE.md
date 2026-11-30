# Evals series

Six sessions over two weeks. Week 1 covers evaluators and review for a credit memo agent. Week 2 covers Harbor evaluations for a coding agent, and the automations that keep evaluation running in production.

| Folder | Contents |
|---|---|
| `rbc-eval-course/`, this repository | The course: this outline, a page for each session, and the worked examples in [`examples/`](examples/) |
| [`rbc-agents/`](https://github.com/xuro-langchain/rbc-agents) | The credit memo agent, and the coding agent in [`src/creditlib_maintainer/`](https://github.com/xuro-langchain/rbc-agents/blob/main/src/creditlib_maintainer) |
| [`pantheon-platform/`](https://github.com/xuro-langchain/rbc-pantheon-platform) | The policy, the gate, and the roles and access rules. Used in sessions 1, 2, 3 and 6 |

The two code repositories are cloned into this one. Each session has one page, next to this file. The page says where each part happens: in `rbc-agents/`, in `pantheon-platform/`, or in LangSmith. The [README](README.md#the-three-folders) says what each folder is for.

## Before the first session

[Session 0 · Setup](SESSION_0_setup.md). About 20 minutes, once. A script confirms that setup is complete.

## Format

Both weeks follow the same order.

| Day | Format |
|---|---|
| Monday | LangChain presents evaluation content and works through examples. RBC follows along |
| Wednesday | RBC tests on their own end, and in the session works with LangChain to build, run and tune evaluators. The evaluations are then used to decide which improvement to build into the agent |
| Friday | LangChain walks through agent improvements based on evaluation results, and reviews how to productionize the flow |

## Week 1: Evaluation & Review

### Session 1 · The agent and example evaluators

LangChain reads a trace of the credit memo agent end to end, shows the evaluations it has today, and writes one evaluator of each kind.

- Page: [Session 1](SESSION_1_agent_and_example_evaluators.md)
- Background: [what the agent does](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#1-what-the-agent-does), [how we evaluate it](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#2-how-we-evaluate-it)
- Worked examples: [`examples/`](examples/)
- Exercise for session 2: propose evaluators for the credit memo agent, based on checks that matter in RBC's own credit work

### Session 2 · Evaluator workshop

RBC and LangChain build on RBC's proposals. We select the evaluators to build, run them on Staging traffic, and review their results in annotation queues.

- Page: [Session 2](SESSION_2_evaluator_workshop.md)
- Reference: the [credit policy](https://github.com/xuro-langchain/rbc-agents/blob/main/data/credit_policy.md)
- In the session: open a pull request with your evaluator in the [platform repository](https://github.com/xuro-langchain/rbc-pantheon-platform/)
- Exercise for session 3: score three candidate fixes to the credit memo agent with the session's evaluators, and recommend which to merge

### Session 3 · Results, enterprise readiness and CI/CD

LangChain compares Wednesday's evaluators with the platform team's reference evaluators, and walks through RBC's recommendation and the candidates' scores. LangChain then covers how the evaluations run in CI/CD, and how access to production data and release approval work.

- Page: [Session 3](SESSION_3_results_readiness_cicd.md)

## Week 2: Harbor Evaluations & Automations

### Session 4 · Harbor and example tasks

LangChain introduces Harbor with a worked example, and then the coding agent and its Harbor suite.

- Page: [Session 4](SESSION_4_harbor_and_example_tasks.md)
- Background: the [coding agent's README](https://github.com/xuro-langchain/rbc-agents/blob/main/src/creditlib_maintainer/README.md)
- Exercise for session 5: propose Harbor tasks for the credit memo agent, for cases that matter in RBC's own work

### Session 5 · Harbor task workshop

RBC and LangChain build on RBC's proposals. We write the tasks, run them in CI, and tune them.

- Page: [Session 5](SESSION_5_harbor_task_workshop.md)
- In the session: open a pull request with your Harbor tasks
- Exercise for session 6: score three candidate improvements to the coding agent, and recommend which to merge

### Session 6 · Results, automations and Engine

LangChain compares Wednesday's tasks with the platform team's reference Harbor tasks, and walks through RBC's recommendation and the candidates' scores. We then cover Harbor in production, the automations that keep evaluation running, and LangSmith Engine's findings.

- Page: [Session 6](SESSION_6_results_automations_engine.md)

## Shared repositories

Everyone works in the same two code repositories and the same LangSmith workspace. [CONTRIBUTING.md](https://github.com/xuro-langchain/rbc-agents/blob/main/CONTRIBUTING.md) has guidelines.

- Work on a branch named `<your-name>/<topic>` and open a pull request. CI does not run on a fork.
- Put your name on what you create, for example `harbor/tasks/<your-name>/` or an evaluator named `<feedback key>_<your-name>`.
- Leave `main`, the certification dataset, the deployments, and any evaluator named `pantheon:…` as they are.

## Troubleshooting

| Issue | Solution |
|---|---|
| A production trace shows no inputs and no outputs | An Evaluator can read content only in Staging |
| "Not found" on a production trace, as a Compliance Reviewer | A reviewer can read only the memos that were sampled for review. Open a memo from the review queue |
| CI did not run on your pull request | Your branch is on a fork, or it conflicts with `main`. Push the branch to the repository, and merge `main` into it |
| The gate's comment says that the evidence is carried forward | Your change can't affect the agent, so the gate did not run it again. This is correct for a change to docs, tests or Harbor tasks |
| A Harbor trial fails with a quota error | The workspace has a limit on sandboxes. Wait five minutes and run the job again |
| Production does not change after an approval | The release starts every 10 minutes, and GitHub can start it late. LangChain can start it by hand |

Setup problems are in [Session 0](SESSION_0_setup.md#troubleshooting).
