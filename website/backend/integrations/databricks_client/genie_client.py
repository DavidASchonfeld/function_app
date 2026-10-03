"""Ask questions to a Databricks Genie Agent (a "Genie space") and get the answer back.

Works with ANY Genie Agent: pass its space ID to GenieClient, or look the ID up
by the agent's title with find_space_id(). Nothing here is specific to one agent.

Credentials come from environment variables (DATABRICKS_HOST plus a token or
service principal), the same way test_connection.py authenticates. The identity
needs "Can Run" on the agent, "Can Use" on its SQL warehouse, and SELECT on the
tables it queries.

Used by ask_genie.py (command-line test); an API router can use it the same way.
"""

from dataclasses import dataclass, field
from datetime import timedelta

from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import OperationFailed
from databricks.sdk.service.dashboards import GenieAttachment, GenieMessage

# How long to wait for Genie to finish answering before giving up.
# The SDK default is 20 minutes, which is far too long for a web request.
DEFAULT_TIMEOUT = timedelta(minutes=2)


class GenieError(Exception):
    """Raised when an agent can't be found or Genie fails to answer."""


@dataclass
class GenieAnswer:
    """Everything Genie returned for one question.

    conversation_id is needed to ask a follow-up question in the same conversation.
    sql, columns and rows are only filled in when Genie ran a query.
    """

    conversation_id: str
    message_id: str
    text: str = ""
    sql: str | None = None
    columns: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)
    suggested_questions: list[str] = field(default_factory=list)


def find_space_id(title: str, workspace_client: WorkspaceClient | None = None) -> str:
    """Return the space ID of the Genie Agent with this exact title.

    Only agents shared with the current identity are visible.
    """
    client = workspace_client or WorkspaceClient()
    page_token = None
    # list_spaces() is paginated, so keep asking until there's no next page.
    while True:
        response = client.genie.list_spaces(page_token=page_token)
        for space in response.spaces or []:
            if space.title == title:
                return space.space_id
        page_token = response.next_page_token
        if not page_token:
            raise GenieError(f'No Genie Agent titled "{title}" is shared with this identity.')


class GenieClient:
    """Talks to one Genie Agent. Create one per agent (space ID)."""

    def __init__(
        self,
        space_id: str,
        workspace_client: WorkspaceClient | None = None,
        timeout: timedelta = DEFAULT_TIMEOUT,
    ) -> None:
        # The WorkspaceClient can be passed in so callers can share one, or swap in a fake for tests.
        self.space_id = space_id
        self.client = workspace_client or WorkspaceClient()
        self.timeout = timeout

    def ask(self, question: str, conversation_id: str | None = None) -> GenieAnswer:
        """Ask a question and wait for the answer.

        Without conversation_id a new conversation is started; with it, the
        question is a follow-up that keeps the earlier context.
        """
        # Send the question without waiting, so the conversation and message IDs are kept.
        # They're needed to look up WHY a message failed (the SDK's own error leaves that out).
        if conversation_id is None:
            pending = self.client.genie.start_conversation(self.space_id, question)
        else:
            pending = self.client.genie.create_message(self.space_id, conversation_id, question)
        sent_conversation_id: str = pending.conversation_id
        sent_message_id: str = pending.message_id

        try:
            # Called directly instead of pending.result(), whose type hints are wrong in the SDK.
            message = self.client.genie.wait_get_message_genie_completed(
                sent_conversation_id, sent_message_id, self.space_id, timeout=self.timeout
            )
        except OperationFailed:
            message = self.client.genie.get_message(self.space_id, sent_conversation_id, sent_message_id)
            status = message.status.value if message.status else "UNKNOWN"
            reason = message.error.error if message.error else "no reason given"
            raise GenieError(f"Genie could not answer ({status}): {reason}") from None
        return self._build_answer(message)

    def _build_answer(self, message: GenieMessage) -> GenieAnswer:
        """Collect the text, SQL, query results and suggestions from the message's attachments."""
        answer = GenieAnswer(conversation_id=message.conversation_id, message_id=message.message_id)
        for attachment in message.attachments or []:
            if attachment.text and attachment.text.content:
                answer.text = attachment.text.content
            if attachment.query:
                answer.sql = attachment.query.query
                # Genie describes what the query does; use it if there's no separate text reply.
                answer.text = answer.text or attachment.query.description or ""
                answer.columns, answer.rows = self._fetch_query_result(message, attachment)
            if attachment.suggested_questions:
                answer.suggested_questions = attachment.suggested_questions.questions or []
        return answer

    def _fetch_query_result(
        self, message: GenieMessage, attachment: GenieAttachment
    ) -> tuple[list[str], list[list[str]]]:
        """Download the rows of the query Genie ran. Returns (column names, rows)."""
        # The SDK marks every field as optional, so skip anything that's missing.
        if attachment.attachment_id is None:
            return [], []
        result = self.client.genie.get_message_attachment_query_result(
            self.space_id, message.conversation_id, message.message_id, attachment.attachment_id
        )
        statement = result.statement_response
        if statement is None:
            return [], []

        columns: list[str] = []
        if statement.manifest and statement.manifest.schema:
            # Keep a placeholder for an unnamed column so names still line up with the row values.
            columns = [column.name or "" for column in statement.manifest.schema.columns or []]
        rows = statement.result.data_array if statement.result and statement.result.data_array else []
        return columns, rows
