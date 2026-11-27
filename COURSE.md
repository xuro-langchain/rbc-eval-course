# Evals series

Six sessions over two weeks, using two demo agents and one demo registry.

| Folder | Contents |
|---|---|
| `rbc-eval-course/`, this repository | The course: this outline, a page for each session, and the worked examples in [`examples/`](examples/) |
| [`rbc-agents/`](https://github.com/xuro-langchain/rbc-agents) | The credit memo agent, and the coding agent in [`src/creditlib_maintainer/`](https://github.com/xuro-langchain/rbc-agents/blob/main/src/creditlib_maintainer) |
| [`pantheon-platform/`](https://github.com/xuro-langchain/rbc-pantheon-platform) | The policy, the gate, and the roles and access rules. Used in sessions 1, 2, 3 and 6 |

The two code repositories are cloned into this one. Each session has one page, next to this file. The page says where each part happens: in `rbc-agents/`, in `pantheon-platform/`, or in LangSmith. The [README](README.md#the-three-folders) says what each folder is for.

## Before the first session

[Session 0 · Setup](SESSION_0_setup.md). About 20 minutes, once. Includes a script that checks your setup.

## Format

Both weeks follow the same order.

| Day | Format |
|---|---|
| Monday | LangChain presents evaluation content and works through examples |
| Wednesday | RBC brings eval ideas, and we run and tune them in together. Evals are used to decide what improvements to build into the agent |
| Friday | LangChain presents the reference answers to the Wednesday session, and reviews how to productionize the flow |

## Week 1: Evaluation & Review

### Session 1 · The agent and example evaluators

The facilitator reads a trace of the credit memo agent, shows the evaluations it has today, and writes one evaluator of each kind.

- Page: [Session 1](SESSION_1_agent_and_example_evaluators.md)
- Background: [what the agent does](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#1-what-the-agent-does), [how we evaluate it](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#2-how-we-evaluate-it)
- Worked examples: [`examples/`](examples/)
- Assignment for session 2: evaluator ideas

### Session 2 · Evaluator workshop

RBC brings evaluator ideas. We work through them live, run them and review results using annotation queues.

- Page: [Session 2](SESSION_2_evaluator_workshop.md)
- Reference: the [credit policy](https://github.com/xuro-langchain/rbc-agents/blob/main/data/credit_policy.md)
- Exercise: make a pull request with your evaluator in the [platform repository](https://github.com/xuro-langchain/rbc-pantheon-platform/)
- Assignment for session 3: Use evaluators to choose one of three candidate improvements for our agent

### Session 3 · Results, enterprise readiness and CI/CD

LangChain reviews how candidate improvements score on evaluators. LangChain then covers how the evaluations run in CI and how access is controlled.

- Page: [Session 3](SESSION_3_results_readiness_cicd.md)

## Week 2: Harbor Evaluations & Automations

### Session 4 · Harbor and example tasks

LangChain introduces Harbor, runs it on a basic task, and then introduces the demo coding agent and its Harbor suite.

- Page: [Session 4](SESSION_4_harbor_and_example_tasks.md)
- Background: the [coding agent's README](https://github.com/xuro-langchain/rbc-agents/blob/main/src/creditlib_maintainer/README.md)
- Assignment for session 5: ideas for Harbor tasks

### Session 5 · Harbor task workshop

You bring task ideas. We work through some tasks, run them in CI, and tune them.

- Page: [Session 5](SESSION_5_harbor_task_workshop.md)
- Exercise: a pull request with your Harbor tasks
- Assignment for session 6: choose one of three candidate improvements for the coding agent

### Session 6 · Results, automations and Engine

LangChain shows the reference tasks, and scores candidate improvements. We cover how Harbor tasks run in production, as well as how to automate evaluation improvements.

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
| Production does not change after an approval | The release starts every 10 minutes, and GitHub can start it late. The facilitator can start it by hand |

Setup problems are in [Session 0](SESSION_0_setup.md#troubleshooting).
