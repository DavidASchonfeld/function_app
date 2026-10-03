"""The list of agents the website offers, and which provider answers for each one.

To add an agent of a kind that already exists, add an AgentInfo to AGENTS.
To add a new kind (e.g. Microsoft Foundry), write a provider module next to genie_provider.py
and add it to PROVIDERS. Used by api/routers/agents.py.
"""

from agents.base import AgentInfo, AgentProvider
from agents.genie_provider import GenieProvider

# Provider name (AgentInfo.provider) -> the object that asks that kind of agent.
PROVIDERS: dict[str, AgentProvider] = {
    "genie": GenieProvider(),
}

# Shown in this order in the website's agent list.
AGENTS: tuple[AgentInfo, ...] = (
    AgentInfo(
        id="fossils",
        name="Fossils",
        provider="genie",
        description="Paleobiology specimen records from the Smithsonian National Museum of Natural History.",
        provider_target="Fossils",
        starter_questions=(
            "How many fossils are in the collection?",
            "Which geologic era has the most specimens?",
            "Which countries were the most fossils collected in?",
            "What are the most common taxonomic names?",
        ),
    ),
)

_AGENTS_BY_ID = {agent.id: agent for agent in AGENTS}


def find_agent(agent_id: str) -> AgentInfo | None:
    """Return the agent with this ID, or None if there isn't one."""
    return _AGENTS_BY_ID.get(agent_id)


def provider_for(agent: AgentInfo) -> AgentProvider:
    """Return the provider that answers for this agent."""
    return PROVIDERS[agent.provider]
