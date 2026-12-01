# Evals series

Six sessions over two weeks. Week 1 covers basic evaluation: evaluators and review for a credit memo agent. Week 2 covers advanced evaluation: Harbor evaluations for a coding agent, the automations that keep evaluation running in production, and LangSmith Engine.

| Folder | Contents |
|---|---|
| `rbc-eval-course/`, this repository | The course: this outline, a page for each session and each exercise, and the worked examples in [`examples/`](examples/) |
| [`rbc-agents/`](https://github.com/xuro-langchain/rbc-agents) | The credit memo agent, and the coding agent in [`src/creditlib_maintainer/`](https://github.com/xuro-langchain/rbc-agents/blob/main/src/creditlib_maintainer) |
| [`pantheon-platform/`](https://github.com/xuro-langchain/rbc-pantheon-platform) | The policy, the gate, and the roles and access rules. Used in sessions 1, 3 and 6, and in the week 1 exercise |

The two code repositories are cloned into this one. Each session that LangChain presents has one page, next to this file, and each week has one exercise page. The page says where each part happens: in `rbc-agents/`, in `pantheon-platform/`, or in LangSmith. The [README](README.md#the-three-folders) says what each folder is for.

## Before the first session

[Session 0 · Setup](SESSION_0_setup.md). About 20 minutes, once. A script confirms that setup is complete.

## Format

Both weeks follow the same order.

| Day | Format |
|---|---|
| Monday | LangChain presents evaluation content and works through examples. RBC follows along. LangChain then goes through the week's exercise |
| Wednesday | RBC meets the LangSmith product team, and hears about the roadmap |
| Friday | RBC shows what it built in the week's exercise. LangChain then walks through agent improvements based on evaluation results, and reviews how to productionize the flow |

RBC works on each week's exercise in its own time, between Monday and Friday.

## Week 1: Basic evaluation

### Session 1 · The agent and example evaluators

LangChain reads a trace of the credit memo agent end to end, shows the evaluations it has today, and writes one evaluator of each kind.

- Page: [Session 1](SESSION_1_agent_and_example_evaluators.md)
- Background: [what the agent does](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#1-what-the-agent-does), [how we evaluate it](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#2-how-we-evaluate-it)
- Worked examples: [`examples/`](examples/)
- This week's exercise: [build evaluators and choose a fix](EXERCISE_WEEK_1_evaluators.md)

### Week 1 exercise · Build evaluators and choose a fix

RBC proposes evaluators for the credit memo agent, builds them, runs them on Staging traffic, and reviews their results in annotation queues. RBC then scores three candidate fixes to the agent with those evaluators, and recommends which to merge.

- Page: [Week 1 exercise](EXERCISE_WEEK_1_evaluators.md)
- Reference: the [credit policy](https://github.com/xuro-langchain/rbc-agents/blob/main/data/credit_policy.md)
- Given on Monday in session 1, and shown on Friday in session 3

### Session 2 · The LangSmith product team

RBC meets the LangSmith product team. The product team presents the roadmap, and RBC gives feedback and asks questions.

### Session 3 · Results, enterprise readiness and CI/CD

RBC shows the evaluators it built in the exercise, and the fix it would merge. LangChain compares them with the platform team's reference evaluators, and walks through the candidates' scores. LangChain then covers how the evaluations run in CI/CD, and how access to production data and release approval work.

- Page: [Session 3](SESSION_3_results_readiness_cicd.md)

## Week 2: Advanced evaluation

### Session 4 · Harbor and example tasks

LangChain introduces Harbor with a worked example, and then the coding agent and its Harbor suite.

- Page: [Session 4](SESSION_4_harbor_and_example_tasks.md)
- Background: the [coding agent's README](https://github.com/xuro-langchain/rbc-agents/blob/main/src/creditlib_maintainer/README.md)
- This week's exercise: [write Harbor tasks and choose an improvement](EXERCISE_WEEK_2_harbor_tasks.md)

### Week 2 exercise · Write Harbor tasks and choose an improvement

RBC proposes Harbor tasks for the credit memo agent, writes them, runs them in CI, and tunes them. RBC then compares three candidate improvements to the coding agent, and recommends which to merge.

- Page: [Week 2 exercise](EXERCISE_WEEK_2_harbor_tasks.md)
- Given on Monday in session 4, and shown on Friday in session 6

### Session 5 · The LangSmith product team

RBC meets the LangSmith product team for the second time. The topics follow from the first session and from what RBC has built so far.

### Session 6 · Results, automations and Engine

RBC shows the Harbor tasks it wrote in the exercise, and the improvement it would merge. LangChain compares them with the platform team's reference Harbor tasks, and walks through the candidates' scores. We then cover Harbor in production, the automations that keep evaluation running, and LangSmith Engine's findings.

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
