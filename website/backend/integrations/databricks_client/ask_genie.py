"""Ask a Genie Agent a question from the terminal and print the answer.

Pick the agent by title (--agent) or by space ID (--space-id). Credentials are
loaded from local.settings.json, the same as test_connection.py.

Run from the website folder:
    python -m integrations.databricks_client.ask_genie --agent "Fossils" "How many fossils are there?"
    python -m integrations.databricks_client.ask_genie --space-id <id> "..."

Ask a follow-up in the same conversation with --conversation-id <id printed by the first run>.
"""

import argparse
import sys

from databricks.sdk.errors.base import DatabricksError

from core.local_settings import load_local_settings
from integrations.databricks_client.genie_client import GenieAnswer, GenieClient, GenieError, find_space_id

# Only print the first few rows so a big result doesn't flood the terminal.
MAX_ROWS_TO_PRINT = 10


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ask a Databricks Genie Agent a question.")
    agent_choice = parser.add_mutually_exclusive_group(required=True)
    agent_choice.add_argument("--agent", help="the Genie Agent's title, e.g. Fossils")
    agent_choice.add_argument("--space-id", help="the Genie Agent's space ID (from its URL)")
    parser.add_argument("--conversation-id", help="continue an earlier conversation")
    parser.add_argument("question", help="the question to ask")
    return parser.parse_args()


def print_answer(answer: GenieAnswer) -> None:
    print(f"Answer:\n  {answer.text or '(no text reply)'}")
    if answer.sql:
        print(f"\nSQL:\n{answer.sql}")
    if answer.columns:
        print(f"\nResult ({len(answer.rows)} rows):")
        print("  " + " | ".join(answer.columns))
        for row in answer.rows[:MAX_ROWS_TO_PRINT]:
            print("  " + " | ".join(str(value) for value in row))
    if answer.suggested_questions:
        print("\nSuggested follow-ups:")
        for suggestion in answer.suggested_questions:
            print(f"  - {suggestion}")
    print(f"\nConversation ID: {answer.conversation_id}")


def main() -> bool:
    """Ask the question and print the answer. Returns True if it worked."""
    args = parse_args()
    try:
        space_id = args.space_id or find_space_id(args.agent)
        answer = GenieClient(space_id).ask(args.question, conversation_id=args.conversation_id)
    except (GenieError, DatabricksError, TimeoutError, ValueError) as error:
        print(f"Asking Genie failed: {error}")
        return False

    print_answer(answer)
    return True


if __name__ == "__main__":
    load_local_settings()
    if not main():
        sys.exit(1)  # A non-zero exit code tells the terminal/CI that the test failed.
