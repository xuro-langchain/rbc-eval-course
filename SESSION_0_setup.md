# Session 0 · Setup

Setup only needs to be run once, and takes about 20 minutes. Each step ends with **You should see**. If you see something else, check [Troubleshooting](#troubleshooting).

## Overview

The series is set up like a bank that runs agents in production. One team owns an agent, and a platform team decides which evaluations each agent has to pass before a change reaches production. LangSmith holds the traces and the scores that both teams work from.

The series uses four shared resources:

| Resource | What it is |
|---|---|
| This repository, `rbc-eval-course/` | The course: the outline, a page for each session, and the worked examples |
| The agent repository, [`rbc-agents/`](https://github.com/xuro-langchain/rbc-agents) | The two agents we evaluate: the credit memo agent and the coding agent |
| The platform repository, [`pantheon-platform/`](https://github.com/xuro-langchain/rbc-pantheon-platform) | The platform team's repository. It defines the evaluations that each agent has to pass before production, so the evaluators are there |
| One [LangSmith](https://smith.langchain.com) workspace | The agents' traces and scores |

You clone the two code repositories into this one, so that the three folders are in one place. The [README](README.md#the-three-folders) says when we work in each.

LangChain has already set up the workspace and deployed the agent. No Docker or model key is needed, because CI runs the agent on each pull request.

## Where we work

| Step | Where |
|---|---|
| 1. Accept the invitations | Email and browser |
| 2. Install git and uv | Terminal |
| 3. Get the code | Terminal: `rbc-eval-course/` |
| 4. Install and run the tests | Terminal: `rbc-agents/` |
| 5. Connect to LangSmith | LangSmith, then `rbc-agents/` |
| 6. Check your setup | Terminal: `rbc-agents/` |
| 7. Open the agent in LangSmith | LangSmith |
| 8. Use the workspace's model key | LangSmith |

## Step 1. Accept the invitations

LangChain sends you four invitations by email:

| Invitation | From | Action |
|---|---|---|
| The course repository | GitHub | Open the email and select **View invitation**, then **Accept invitation** |
| The agent repository | GitHub | The same |
| The platform repository | GitHub | The same |
| The LangSmith workspace | LangSmith | Open the email and follow the link to join. Sign in with the email address that the invitation went to |

If you can't find the GitHub emails, you can also accept at <https://github.com/xuro-langchain/rbc-eval-course/invitations>, <https://github.com/xuro-langchain/rbc-agents/invitations> and <https://github.com/xuro-langchain/rbc-pantheon-platform/invitations>.

**You should see:** the three repositories open in your browser without a "404" page, and LangSmith opens with the name of the series workspace in the top left corner.

## Step 2. Install git and uv

Check that `git` and `uv` are installed:

```bash
git --version
uv --version
```

If `uv` is missing, install it and then open a new terminal window:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

On Windows, or if you prefer another way to install it, see the [uv installation page](https://docs.astral.sh/uv/getting-started/installation/). If `git` is missing, see [git-scm.com](https://git-scm.com/downloads).

**You should see:** each command prints a version number, for example `git version 2.39.5` and `uv 0.9.5`.

## Step 3. Get the code

Clone this repository, and then clone the two code repositories into it:

```bash
git clone https://github.com/xuro-langchain/rbc-eval-course.git
cd rbc-eval-course
git clone https://github.com/xuro-langchain/rbc-agents.git
git clone https://github.com/xuro-langchain/rbc-pantheon-platform.git pantheon-platform
```

The commands in the session pages are written for this layout.

**You should see:** `ls` prints `examples`, `pantheon-platform` and `rbc-agents`, next to the session pages.

## Step 4. Install and run the tests

We install the agent repository's dependencies and run its tests. The tests don't call a model, so they need no key.

**In `rbc-agents/`:**

```bash
uv sync
uv run pytest -q
```

The first `uv sync` downloads Python packages and can take a minute.

**You should see:** a last line like `18 passed`.

## Step 5. Connect to LangSmith

The code uses your own LangSmith API key, so what you can see depends on your role.

To create the key:

1. In LangSmith, open **Settings** at the bottom of the left sidebar.
2. Under **Access and Security**, select **API Keys**.
3. Select **Create API key**, give it a name such as `evals-series`, and create it.
4. Copy the key. LangSmith shows it only this one time.

You also need the workspace ID. LangChain can give it to you, or you can read it from your browser's address bar when the workspace is open. It is the long ID that follows `/o/`, as in `smith.langchain.com/o/1a2b3c4d-.../`.

Both go in a file named `.env`.

**In `rbc-agents/`:**

```bash
cp .env.example .env
```

Open `rbc-agents/.env` and fill in three settings: the first two, and `YOUR_NAME`. For `YOUR_NAME`, write your first name in lower case as one word. The scripts in the sessions put this name on the branches and files they create for you.

```bash
LANGSMITH_API_KEY=<the key that you copied>
LANGSMITH_WORKSPACE_ID=<the workspace ID>
YOUR_NAME=<your first name>
```

The platform repository uses the same file, so we copy it there too.

**In `rbc-agents/`:**

```bash
cp .env ../pantheon-platform/.env
```

Git ignores `.env` in both repositories, so your key stays on your machine.

**You should see:** a file named `.env` in `rbc-agents/` and in `pantheon-platform/`.

## Step 6. Check your setup

`scripts/check_setup.py` tests each step above. It changes nothing.

**In `rbc-agents/`:**

```bash
uv run python scripts/check_setup.py
```

**You should see:**

```
Checking your setup for the evals series

  ok     .env has your LangSmith API key and the workspace ID
  ok     .env has your name: priya
  ok     Your key reaches the workspace and sees the `credit-memo` agent
  ok     You can read a Staging trace in full
  ok     In Production you see runs and scores, and the content is hidden. This is correct for an Evaluator
  ok     The platform repository is next to this one, with its .env

You are ready for the first session.
```

If a line starts with `FIX`, the script tells you what to change. Make the change and run it again.

The fourth line depends on your role. Most participants hold the Evaluator role, which can read everything in Staging and only the scores in Production.

## Step 7. Open the agent in LangSmith

1. In LangSmith, select **Tracing** in the left sidebar, and then **Credit Memo Agent**.
2. At the top left of the page there is a menu with the name of an environment. Switch it to **Staging**.
3. Open any row. The trace shows the request, the tool calls and the memo at the end.
4. In the left sidebar, select **Custom Apps**, and open the agent registry app. This app lists each agent with its risk tier and its last certification.

## Step 8. Use the workspace's model key

The Playground reads model keys from your browser by default. In this series, the LLM judges use a key that the workspace holds, so set the Playground to use that key. You do this once.

1. In the left sidebar, select **Playground**.
2. Open **Secrets & API keys**, and choose **Workspace**.

If you skip this step, a run in the Playground or in the Evaluator Playground can fail with a 403 error.

Next: [Session 1](SESSION_1_agent_and_example_evaluators.md).

## Troubleshooting

| Issue | Solution |
|---|---|
| A run in the Playground or the Evaluator Playground fails with `403` and `Forbidden` | The Playground used a key from your browser. Open **Secrets & API keys** and choose **Workspace** ([step 8](#step-8-use-the-workspaces-model-key)). |
| A repository link shows a 404 page | You haven't accepted the GitHub invitation, or you are signed in to GitHub with a different account. Open the invitation link in step 1 |
| `uv: command not found` after you installed it | Open a new terminal window |
| `uv run pytest -q` reports a failure | Run `git status` in `rbc-agents/`. If you changed a file, undo the change. If you didn't, tell LangChain and include the output |
| `check_setup.py` says there is no `.env` file | Run `cp .env.example .env` in `rbc-agents/`, and fill in the settings (step 5) |
| `check_setup.py` says `YOUR_NAME` is empty | Add your first name after `YOUR_NAME=` in `rbc-agents/.env` (step 5), and copy the file to `pantheon-platform/` again |
| `check_setup.py` says your key can't see the agent | Check that the workspace ID in `.env` is the one for the series, with no spaces or quotes. Then check that you joined the workspace in step 1. If both are right, you may not have a role yet, so ask LangChain |
| `check_setup.py` says that Staging content is hidden | Your role is not Evaluator yet. Ask LangChain to check it |
| LangSmith opens a different workspace | Select the workspace name in the top left corner and switch to the workspace for the series |
