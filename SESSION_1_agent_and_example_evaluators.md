# Session 1 · The agent and example evaluators

Week 1, Monday. LangChain presents and RBC follows along. At the end, LangChain goes through what RBC shows on Friday, and the backup exercise.

In our demo, a fictional agent team owns the credit memo agent, and a fictional platform team owns the checks that it has to pass. This session covers the agent team's side. We look at the agent, the evaluations that it has today, and the kinds of evaluator that we can add.

## Goals

- Read a trace of the credit memo agent
- Know the four kinds of evaluator we use, with one worked example of each
- Know what to show on Friday, and what the backup exercise asks for

## Prepare

Finish [Session 0 · Setup](SESSION_0_setup.md). `scripts/check_setup.py` should end with `You are ready for the first session.`

## Agenda

### 1. The agent

Before we evaluate an agent, we need to know what it does and what a good result looks like. A trace shows each step that the agent took for one request, and it is what every evaluator in this series reads.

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

An agent in production already has some checks. The certification dataset is the set of requests that the agent has to pass before a change can ship, and each request has a reference memo to compare with.

We compare two experiments on it, an early prototype and the current version, to see what the current checks measure.

To follow along, open **Datasets & Experiments**, and then `credit-memo-certification`.

### 3. Evaluator types

The evaluators in this series are of four kinds. They differ in what they read, and that decides where each one can run. An online evaluator scores the agent's real traffic, where there is no reference to compare with. An offline evaluator scores an experiment on a dataset, where each request has a reference memo.

LangChain writes and runs one evaluator of each kind. The finished examples are in [`examples/`](examples/), and each one below has the text to paste and a question to send, so you can run them yourself afterwards.

| Kind | Online or offline | Example | Question |
|---|---|---|---|
| Code, no reference | Online | [`ratios_in_range.py`](examples/ratios_in_range.py) | Does the memo state three plausible ratios? |
| Code, with a reference | Offline | [`fiscal_year_matches.py`](examples/fiscal_year_matches.py) | Does the memo use the same fiscal year as the reference memo? |
| LLM judge | Online | [`concise_rationale.md`](examples/concise_rationale.md) | Is the rationale short enough for a committee? |
| Trajectory | Online | [`tool_results.py`](examples/tool_results.py) | How many tool results did the agent read? |

#### Sending a question to the agent

The three online examples score the agent's Staging traffic. So, for each one, we create the evaluator, send the agent a question, and read the score on the new trace. The [appendix](#appendix-the-examples-from-a-terminal) has a terminal command for each example.

In LangSmith, open **Deployments**, select the credit memo agent's Staging deployment, and open **Studio**. Add a human message with the question, and submit it.

An online evaluator scores the runs that arrive after you create it. The score shows on the trace a few minutes after the run ends.

#### Code evaluator, no reference

The example is `ratios_in_range`, and it is online. We use a code evaluator when the rule can be written exactly. It costs almost nothing, it gives the same answer each time, and it needs no reference, so it can run on production traffic.

1. Open the Credit Memo Agent, switch to **Staging**, and open the **Online Evaluators** tab.
2. Select **+ Evaluator**, and then **Code Evaluator**. Name it `ratios_in_range_<your-name>`.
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

#### Code evaluator, with a reference

The example is `fiscal_year_matches`, and it is offline.

- We compare with a reference when the right answer is known for each request. That is true only on a dataset, so this kind scores an experiment, and there is no question to send.
- The example scores an experiment that already exists, and no agent runs.
- The experiment's name is in LangSmith, under **Datasets & Experiments**, then `credit-memo-certification`.

**In `rbc-agents/`:**

```bash
uv run --env-file .env python ../examples/fiscal_year_matches.py "<the experiment's name>"
```

**You should see** a line such as `fiscal_year_matches: 48 of 48 runs`, and a new score column on the experiment in LangSmith.

#### LLM judge

The example is `concise_rationale`, and it is online. We use an LLM judge when the check needs judgement that code can't express, such as whether a rationale is short enough. A judge can be wrong, so in the backup exercise you check one against a person's verdicts. LangChain creates the judge in the session.

1. In the **Online Evaluators** tab of the agent's Staging environment, select **+ Evaluator**, and then **LLM-as-a-Judge Evaluator**. Name it `concise_rationale_<your-name>`.
2. In **Prompt Editor**, select **Mustache**. Then paste this prompt in place of the starter text:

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

3. Under **Variable Mappings**, select **Select path** next to `{{memo}}`, and choose `output.structured_response`.
4. Choose the model. Select the model name above the prompt, then **Select a preset**, then **Pantheon judge**, and **Apply**. This preset uses the workspace's model key.
5. Under **Feedback Configuration**, change the name `conciseness` to `concise_rationale`. Leave **Include reasoning** on and the response format as **Boolean**. Then select **Create**.
6. Send this question:

   ```
   Draft the credit memo for borrower B031, and explain each policy exception in full.
   ```

**You should see** `concise_rationale` with a score of 0 and one sentence that says why. The agent writes long rationales, so the judge fails most memos.

#### Trajectory evaluator

The example is `tool_results`. It is online, and it scores a whole thread where the others score one run. We use a trajectory evaluator when the question is about what the agent did, and the memo alone can't answer it.

1. In the **Online Evaluators** tab, select **+ Evaluator**, and then **Code Evaluator**. Name it `tool_results_<your-name>`.
2. Under **Trigger On**, select **Threads**. Then, under **Evaluator input**, select **Trajectory**.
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

We look at examples of errors that our evaluators missed, and we discuss why they missed them.

The backup exercise is to build evaluators that close these gaps.

## For Friday

On Friday, in session 3, RBC shows the evaluators it has set up on its own agents, and how the agents' performance is tracking. LangChain answers questions. A good demo covers:

- Which agents have evaluators, and what each evaluator checks
- How the scores are tracking, and one run that an evaluator failed
- What was hard or unclear

The backup is the [week 1 exercise](EXERCISE_WEEK_1_evaluators.md), on the demo agents. LangChain goes through it at the end of this session. In short:

1. Propose evaluators for the credit memo agent, from checks that matter in RBC's own credit work.
2. Build them, run them on Staging traffic, and review what they score.
3. Align the `fair_lending` judge with your own verdicts.
4. Score three candidate fixes to the agent with your evaluators, and recommend one.

Session 2, on Wednesday, is with the LangSmith product team, so send LangChain your questions as they come up.

## Recap

- The agent takes four steps: borrower file, ratios in a sandbox, policy search, memo.
- An evaluator can read the memo alone, the memo and a reference, or the trajectory. It can be code or an LLM judge.
- The agent's team owns the agent. The platform team owns the evaluations that the agent has to pass, which is why the evaluators are in `pantheon-platform/`.

Next: your own evaluators, or the [week 1 exercise](EXERCISE_WEEK_1_evaluators.md), then [Session 3 · Results, enterprise readiness and CI/CD](SESSION_3_results_readiness_cicd.md) on Friday

## Appendix: the examples from a terminal

Each command tries an example on the Staging runs that are there already, and creates nothing in LangSmith. `try_evaluator.py` is in `pantheon-platform/` because the platform team owns the evaluators that run on an agent's traffic.

| Example | Folder | Command |
|---|---|---|
| Send a question | `rbc-agents/` | `uv run --env-file .env python ../examples/ask_agent.py "<the question>"` |
| `ratios_in_range` | `pantheon-platform/`, after `uv sync` | `uv run --env-file .env python try_evaluator.py ../examples/ratios_in_range.py --project credit-memo-staging` |
| `concise_rationale` | `rbc-agents/`, with a model key in `.env` | `uv run --env-file .env python ../examples/try_locally.py ../examples/concise_rationale.md` |
| `tool_results` | `rbc-agents/` | `uv run --env-file .env python ../examples/try_locally.py ../examples/tool_results.py` |
