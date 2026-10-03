"""The shapes every agent shares, whatever service it runs on (Databricks Genie, Microsoft Foundry, ...).

The API (api/routers/agents.py) only talks to these types, so a new kind of agent plugs in by
adding a provider that returns an AgentReply. Changing a field here changes the JSON the
frontend receives (frontend/src/lib/api.js).
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class AgentInfo:
    """What the website shows about one agent, plus what's needed to reach it.

    provider picks the provider module (see registry.py). provider_target is that provider's
    name for the agent, e.g. a Genie Agent's title.
    """

    id: str
    name: str
    provider: str
    description: str
    provider_target: str
    starter_questions: tuple[str, ...] = ()


@dataclass
class AgentReply:
    """One answer from any agent.

    conversation_id is sent back with the next question to keep the context.
    sql, columns and rows are only filled in by agents that query data (Genie Agents).
    """

    conversation_id: str
    text: str = ""
    sql: str | None = None
    columns: list[str] = field(default_factory=list)
    # Sequence (a read-only list) instead of list: Genie's rows are typed list[list[str]], and the
    # type checker only accepts those here if this field promises not to change them.
    rows: Sequence[Sequence[str | None]] = field(default_factory=list)
    suggested_questions: list[str] = field(default_factory=list)


class AgentError(Exception):
    """Raised when an agent can't be reached or can't answer. The message is shown to the user."""


class AgentProvider(Protocol):
    """Asks one kind of agent a question.

    Every provider class (e.g. GenieProvider) must have an ask() method shaped like the one below.
    It doesn't need to inherit from this class; the type checker compares the shapes.
    """

    def ask(self, agent: AgentInfo, question: str, conversation_id: str | None) -> AgentReply: ...
