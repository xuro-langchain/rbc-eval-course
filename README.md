# RBC evals series

Six sessions over two weeks, on how to evaluate agents with LangSmith. All data is synthetic.

This repository is the course: the outline, a page for each session and each exercise, and the worked examples. The code is in two other repositories, which you clone into this folder in [Session 0](SESSION_0_setup.md).

Start with [COURSE.md](COURSE.md).

## The three folders

```
rbc-eval-course/           this repository: the course
├── COURSE.md              the outline
├── SESSION_0 … SESSION_6  setup, and a page for each session that LangChain presents
├── EXERCISE_WEEK_1, _2    the exercise for each week
├── examples/              the worked example evaluators from session 1
├── rbc-agents/            the agent repository
└── pantheon-platform/     the platform repository
```

| Folder | What it is | When we work in it |
|---|---|---|
| `rbc-eval-course/`, this folder | The course. Nothing here runs in production | We read the session pages here, and run the worked examples in `examples/` |
| [`rbc-agents/`](https://github.com/xuro-langchain/rbc-agents) | The two agents we evaluate: the credit memo agent, and the coding agent `creditlib-maintainer`. It belongs to the team that builds the agents | When we run or change an agent, score its experiments, or write Harbor tasks for it. Sessions 1, 4 and 6, and both exercises |
| [`pantheon-platform/`](https://github.com/xuro-langchain/rbc-pantheon-platform) | The rules an agent has to pass before production: the policy, the gate that CI runs, the required evaluators, and the roles and access rules. It belongs to the platform team | When we try a code evaluator on real runs and propose it, and when we read how the gate, access and automations are defined. Sessions 1, 3 and 6, and the week 1 exercise |

A lot of the work also happens in LangSmith, in one shared workspace. Each session page says so where it does.

## How the session pages name a folder

Each session page starts with a table that says where each part happens. Each command block has a line above it that names the folder to run it in, for example **In `rbc-agents/`**. The paths in that block start from that folder.
