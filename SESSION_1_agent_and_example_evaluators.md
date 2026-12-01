# Session 1 · The agent and example evaluators

Week 1, Monday. LangChain presents, and RBC follows along.

In production, the team that owns an agent has to show that the agent works before a change ships. This session is the starting point for that: the agent, the evaluations that it has today, and the kinds of evaluator that we can add.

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
| 3. Four worked examples | LangSmith, for the three online examples. The offline example runs from `rbc-agents/`. The finished files are in `examples/` in this folder |
| 4. What is not evaluated yet | LangSmith |
| Exercise for session 2 | LangSmith, and `rbc-agents/data/credit_policy.md` |

## Agenda

### 1. The agent

We read one Staging trace from top to bottom. The agent loads the borrower's file, computes three ratios with Python in a sandbox, searches the credit policy, and writes the memo.

To follow along, open **Tracing**, then **Credit Memo Agent**, switch to **Staging**, and open a trace.

To send your own request to the agent in Staging, use [`examples/ask_agent.py`](examples/ask_agent.py). If you give it a message, it sends that one request. If you give it none, it starts a conversation in the terminal. The request becomes a thread in Staging, so the online evaluators score it.

**In `rbc-agents/`:**

```bash
uv run --env-file .env python ../examples/ask_agent.py "Draft the credit memo for borrower B001."
```

**You should see** the memo after about a minute, and then the thread's ID.

Background: [what the agent does](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#1-what-the-agent-does) and [how we evaluate it](https://github.com/xuro-langchain/rbc-agents/blob/main/README.md#2-how-we-evaluate-it), in the agent repository's README.

### 2. The evaluations it has today

The agent has a certification dataset of 16 requests with reference memos. We compare two experiments on it: an early prototype and the current version.

To follow along, open **Datasets & Experiments**, and then `credit-memo-certification`.

### 3. Four worked examples

LangChain writes and runs one evaluator of each kind. The finished examples are in [`examples/`](examples/), and each one below has the text to paste and a question to send, so you can run them yourself afterwards.

An online evaluator scores the agent's real traffic and has no reference to compare with. An offline evaluator scores an experiment on a dataset, where each request has a reference memo.

| Kind | Online or offline | Example | Question |
|---|---|---|---|
| Code, no reference | Online | [`ratios_in_range.py`](examples/ratios_in_range.py) | Does the memo state three plausible ratios? |
| Code, with a reference | Offline | [`fiscal_year_matches.py`](examples/fiscal_year_matches.py) | Does the memo use the same fiscal year as the reference memo? |
| LLM judge | Online | [`concise_rationale.md`](examples/concise_rationale.md) | Is the rationale short enough for a committee? |
| Trajectory | Online | [`tool_results.py`](examples/tool_results.py) | How many tool results did the agent read? |

**Send a question to the agent.** The three online examples score the agent's Staging traffic. So, for each one, we create the evaluator, send the agent a question, and read the score on the new trace. The [appendix](#appendix-the-examples-from-a-terminal) has a terminal command for each example.

In LangSmith, open **Deployments**, select the credit memo agent's Staging deployment, and open **Studio**. Add a human message with the question, and submit it.

An online evaluator scores the runs that arrive after you create it. The score shows on the trace a few minutes after the run ends.

**Code, no reference: `ratios_in_range`.** This one is online.

1. Open the Credit Memo Agent, switch to **Staging**, and open the **Online Evaluators** tab.
2. Add a new code evaluator, and name it `ratios_in_range_<your-name>`.
3. Paste this in place of the starter code, and select **Create**:

   ```python
   def perform_eval(run, example=None):
       # A ratio outside these bounds is almost always a mistake in the arithmetic, for example a value in thousands.
       plausible = {"dscr": (0, 20), "leverage": (0, 50), "current_ratio": (0, 20)}
       memo = (run["outputs"] or {}).get("structured_response") or {}
       in_range = all(
           isinstance(memo.get(ratio), (int, float)) and low < memo[ratio] < high
           for ratio, (low, high) in plausible.items()
       )
       return {"ratios_in_range": in_range}
   ```

4. Send this question:

   ```
   Draft the credit memo for borrower B001.
   ```

**You should see** `ratios_in_range` with a score of 1 on the new Staging trace.

**Code, with a reference: `fiscal_year_matches`.** This one is offline. It scores an experiment, where each request has a reference memo, so there is no question to send. The example scores an experiment that already exists, and no agent runs. The experiment's name is in LangSmith, under **Datasets & Experiments**, then `credit-memo-certification`.

**In `rbc-agents/`:**

```bash
uv run --env-file .env python ../examples/fiscal_year_matches.py "<the experiment's name>"
```

**You should see** a line such as `fiscal_year_matches: 48 of 48 runs`, and a new score column on the experiment in LangSmith.

**LLM judge: `concise_rationale`.** This one is online. LangChain creates the judge in the session.

1. In the **Online Evaluators** tab of the agent's Staging environment, add an LLM-as-a-judge evaluator. Name it `concise_rationale_<your-name>`.
2. Paste this prompt:

   ```
   You review credit memos for a bank's credit committee.

   Read the memo below. Look only at its rationale.

   Pass the memo if the rationale is five sentences or fewer and each sentence adds a fact or a reason.
   Fail it if the rationale is longer, or if it repeats the ratios without saying what they mean for the decision.

   Give your verdict and one sentence that says why.

   <memo>
   {{memo}}
   </memo>
   ```

3. Map the `{{memo}}` variable to `output.structured_response`.
4. Set the feedback to one boolean named `concise_rationale`, with reasoning turned on, and select **Create**.
5. Send this question:

   ```
   Draft the credit memo for borrower B031, and explain each policy exception in full.
   ```

**You should see** `concise_rationale` with a score of 0 and one sentence that says why. The agent writes long rationales, so the judge fails most memos.

**Trajectory: `tool_results`.** This one is online, and it scores a whole thread where the others score one run.

1. In the **Online Evaluators** tab, add a new code evaluator. Name it `tool_results_<your-name>`.
2. Select **Enable advanced features**. Then switch the **Runs** / **Threads** toggle to **Threads**, and under **Evaluator input** choose **Trajectory**.
3. Paste this in place of the starter code, and select **Create**:

   ```python
   def evaluate(ctx):
       messages = ctx.trajectory["messages"]
       return {"tool_results": sum(message.get("role") == "tool" for message in messages)}
   ```

4. Send this question, and then the second one in the same thread:

   ```
   Draft the credit memo for borrower B005.
   ```

   ```
   Double-check the coverage figure before I send this.
   ```

**You should see** `tool_results` on the thread, with the number of tool results that the agent read. LangSmith scores a thread after it has been quiet for a while, so this score takes longer than the others.

### 4. What is not evaluated yet

Last, we look at what today's required checks cover. We also look at two scores that the agent has and that no check requires.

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
- The agent's team owns the agent. The platform team owns the evaluations that the agent has to pass, which is why the evaluators are in `pantheon-platform/`.

Next: [Session 2 · Evaluator workshop](SESSION_2_evaluator_workshop.md)

## Appendix: the examples from a terminal

Each command tries an example on the Staging runs that are there already, and creates nothing in LangSmith. `try_evaluator.py` is in `pantheon-platform/` because the platform team owns the evaluators that run on an agent's traffic.

| Example | Folder | Command |
|---|---|---|
| Send a question | `rbc-agents/` | `uv run --env-file .env python ../examples/ask_agent.py "<the question>"` |
| `ratios_in_range` | `pantheon-platform/`, after `uv sync` | `uv run --env-file .env python try_evaluator.py ../examples/ratios_in_range.py --project credit-memo-staging` |
| `concise_rationale` | `rbc-agents/`, with a model key in `.env` | `uv run --env-file .env python ../examples/try_locally.py ../examples/concise_rationale.md` |
| `tool_results` | `rbc-agents/` | `uv run --env-file .env python ../examples/try_locally.py ../examples/tool_results.py` |
