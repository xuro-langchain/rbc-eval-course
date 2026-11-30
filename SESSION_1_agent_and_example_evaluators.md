# Session 1 · The agent and example evaluators

Week 1, Monday. LangChain presents, and RBC follows along.

## Goals

- Read a trace of the credit memo agent
- Know the four kinds of evaluator we use, with one worked example of each
- Start the exercise for session 2: propose evaluators for the credit memo agent

## Prepare

Finish [Session 0 · Setup](SESSION_0_setup.md). `scripts/check_setup.py` should end with `You are ready for the first session.`

## Where we work

| Part | Where |
|---|---|
| 1. The agent | LangSmith. To send your own request, `rbc-agents/` |
| 2. The evaluations it has today | LangSmith |
| 3. Four worked examples | `examples/` in this folder. We run one from `pantheon-platform/`, two from `rbc-agents/`, and create two in LangSmith |
| 4. What is not evaluated yet | LangSmith |
| Exercise for session 2 | LangSmith, and `rbc-agents/data/credit_policy.md` |

## Agenda

### 1. The agent

We read one Staging trace from top to bottom: the borrower's file, the Python that computes three ratios in a sandbox, the search of the credit policy, and the memo.

To follow along: **Tracing**, then **Credit Memo Agent**, switch to **Staging**, open a trace.

To send your own request to the agent in Staging, use [`examples/ask_agent.py`](examples/ask_agent.py). With a message, it sends that one request. With none, it starts a conversation in the terminal. The request becomes a thread in Staging, so the online evaluators score it.

**In `rbc-agents/`:**

```bash
uv run --env-file .env python ../examples/ask_agent.py "Draft the credit memo for borrower B001."
```

**You should see** the memo after about a minute, and then the thread's ID.

Background: [what the agent does](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#1-what-the-agent-does) and [how we evaluate it](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#2-how-we-evaluate-it), in the agent repository's README.

### 2. The evaluations it has today

The agent has a certification dataset of 16 requests with reference memos. We compare two experiments on it: an early prototype and the current version.

To follow along: **Datasets & Experiments**, then `credit-memo-certification`.

### 3. Four worked examples

LangChain writes and runs one evaluator of each kind. The finished examples are in [`examples/`](examples/), and you can run them yourself afterwards.

An online evaluator scores the agent's real traffic and has no reference to compare with. An offline evaluator scores an experiment on a dataset, where each request has a reference memo.

| Kind | Online or offline | Example | Question |
|---|---|---|---|
| Code, no reference | Online | [`ratios_in_range.py`](examples/ratios_in_range.py) | Does the memo state three plausible ratios? |
| Code, with a reference | Offline | [`fiscal_year_matches.py`](examples/fiscal_year_matches.py) | Does the memo use the same fiscal year as the reference memo? |
| LLM judge | Online | [`concise_rationale.md`](examples/concise_rationale.md) | Is the rationale short enough for a committee? |
| Trajectory | Online | [`tool_results.py`](examples/tool_results.py) | How many tool results did the agent read? |

**Code, no reference.** The platform repository has the script that tries a code evaluator on real Staging runs. It writes nothing to LangSmith.

**In `pantheon-platform/`:**

```bash
uv sync
uv run --env-file .env python try_evaluator.py ../examples/ratios_in_range.py --project credit-memo-staging
```

**Code, with a reference.** The example scores an experiment that already exists, so no agent runs. The experiment's name is in LangSmith, under **Datasets & Experiments**, then `credit-memo-certification`.

**In `rbc-agents/`:**

```bash
uv run --env-file .env python ../examples/fiscal_year_matches.py "<the experiment's name>"
```

**LLM judge.** LangChain creates the judge in LangSmith, under **Online Evaluators** in the agent's Staging environment. The command below tries the prompt on the latest Staging memos first. It needs a model key in `rbc-agents/.env`, so you can watch this one.

**In `rbc-agents/`:**

```bash
uv run --env-file .env python ../examples/try_locally.py ../examples/concise_rationale.md
```

**Trajectory.** LangChain creates it in LangSmith, as a code evaluator on threads. The command below tries the function on the latest Staging threads first.

**In `rbc-agents/`:**

```bash
uv run --env-file .env python ../examples/try_locally.py ../examples/tool_results.py
```

### 4. What is not evaluated yet

We look at what today's required checks cover, and at two scores that nothing requires.

## Exercise for session 2

Propose evaluators for this agent. Some should be ones that code can check, and some should need judgement. For each, write down:

- **Name**: a feedback key, such as `ratios_in_range`
- **Question**: what it answers, in one sentence
- **Reads**: the memo, the reference memo, or the trajectory
- **Pass rule**: when a run passes

Read the credit policy, [`rbc-agents/data/credit_policy.md`](https://github.com/xuro-langchain/rbc-agents/blob/main/data/credit_policy.md), and ten Staging memos before you choose.

## Recap

- The agent takes four steps: borrower file, ratios in a sandbox, policy search, memo.
- An evaluator can read the memo alone, the memo and a reference, or the trajectory. It can be code or an LLM judge.
- `pantheon-platform/try_evaluator.py` runs a code evaluator on real Staging runs and writes nothing to LangSmith. `examples/try_locally.py` does the same for a judge prompt and a trajectory evaluator.

Next: [Session 2 · Evaluator workshop](SESSION_2_evaluator_workshop.md)
