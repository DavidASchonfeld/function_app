"""Answers questions with a Databricks Genie Agent.

A thin translation layer: the real work is done by GenieClient (integrations/databricks_client/genie_client.py),
which the command-line tool ask_genie.py also uses. This only turns its GenieAnswer into the
shared AgentReply. Registered under the "genie" provider name in registry.py.
"""

from functools import cache

from databricks.sdk.errors.base import DatabricksError

from agents.base import AgentError, AgentInfo, AgentReply
from integrations.databricks_client.genie_client import GenieClient, GenieError, find_space_id


@cache
def _client_for(genie_agent_title: str) -> GenieClient:
    """Return a GenieClient for the Genie Agent with this title.

    Cached because finding the agent's ID means listing every Genie Agent, which is slow,
    and the ID doesn't change while the app runs.
    """
    return GenieClient(find_space_id(genie_agent_title))


class GenieProvider:
    """Asks Genie Agents. AgentInfo.provider_target is the Genie Agent's exact title."""

    def ask(self, agent: AgentInfo, question: str, conversation_id: str | None) -> AgentReply:
        try:
            answer = _client_for(agent.provider_target).ask(question, conversation_id=conversation_id)
        except (GenieError, DatabricksError, ValueError) as error:
            # ValueError is what the SDK raises when Databricks credentials are missing.
            raise AgentError(str(error)) from error
        return AgentReply(
            conversation_id=answer.conversation_id,
            text=answer.text,
            sql=answer.sql,
            columns=answer.columns,
            rows=answer.rows,
            suggested_questions=answer.suggested_questions,
        )
