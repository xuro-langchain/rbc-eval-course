"""Send your own messages to the credit memo agent in Staging, from the terminal.

Run it in rbc-agents/. With a message, it sends that one request. With none, it starts a conversation:

    uv run --env-file .env python ../examples/ask_agent.py "Draft the credit memo for borrower B001."
    uv run --env-file .env python ../examples/ask_agent.py

Each run of the script is one thread in Staging, so the online evaluators score it like any other request.
"""
import pathlib
import sys

from langgraph_sdk import get_sync_client

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "rbc-agents" / "scripts"))
from traffic import deployment_url  # noqa: E402

client = get_sync_client(url=deployment_url("staging"))
thread = client.threads.create(metadata={"line_of_business": "commercial_banking", "source": "ask_agent"})


def ask(message: str) -> None:
    """Send one turn on the thread and print the agent's reply."""
    state = client.runs.wait(thread["thread_id"], "credit_memo", input={"messages": [{"role": "user", "content": message}]})
    print(f"\n{state['messages'][-1]['content']}\n")


if len(sys.argv) > 1:
    ask(" ".join(sys.argv[1:]))
else:
    print("Type a message for the agent. An empty line ends the conversation.")
    try:
        while message := input("> ").strip():
            ask(message)
    except (EOFError, KeyboardInterrupt):   # Ctrl-D or Ctrl-C ends the conversation too.
        print()
print(f"Thread {thread['thread_id']}. Find it in LangSmith: Tracing, Credit Memo Agent, Staging, Threads.")
