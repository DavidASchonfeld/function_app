"""The /api/agents endpoints: list the agents and ask one a question.

The website (frontend/src/lib/api.js) calls these. Which agents exist and how each is reached
is decided in agents/registry.py, so this file doesn't change when agents are added.
"""

import logging

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from agents.base import AgentError, AgentInfo, AgentReply
from agents.registry import AGENTS, find_agent, provider_for

# Long enough for any real question, short enough to stop accidental pastes of whole documents.
MAX_QUESTION_LENGTH = 2000

router = APIRouter(tags=["agents"])


class AgentSummary(BaseModel):
    """What the website needs to list an agent. Leaves out how it's reached (provider_target)."""

    id: str
    name: str
    provider: str
    description: str
    starter_questions: list[str]


class Question(BaseModel):
    """A question for an agent. Pass the conversation_id from the last reply to ask a follow-up."""

    question: str = Field(min_length=1, max_length=MAX_QUESTION_LENGTH)
    conversation_id: str | None = None


class Reply(BaseModel):
    """An agent's answer. Mirrors agents.base.AgentReply."""

    conversation_id: str
    text: str
    sql: str | None
    columns: list[str]
    rows: list[list[str | None]]
    suggested_questions: list[str]


def _summarize(agent: AgentInfo) -> AgentSummary:
    return AgentSummary(
        id=agent.id,
        name=agent.name,
        provider=agent.provider,
        description=agent.description,
        starter_questions=list(agent.starter_questions),
    )


@router.get("/agents")
def list_agents() -> list[AgentSummary]:
    """List every agent the website offers, in display order."""
    return [_summarize(agent) for agent in AGENTS]


# A plain "def" (not "async def") on purpose: agents can take a minute to answer, and FastAPI runs
# plain functions in a thread pool, so one slow answer doesn't block other requests.
@router.post("/agents/{agent_id}/messages")
def ask_agent(agent_id: str, body: Question) -> Reply:
    """Ask an agent a question and wait for its answer."""
    agent = find_agent(agent_id)
    if agent is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f'There is no agent called "{agent_id}".')

    try:
        reply: AgentReply = provider_for(agent).ask(agent, body.question, body.conversation_id)
    except TimeoutError:
        raise HTTPException(
            status.HTTP_504_GATEWAY_TIMEOUT, f"{agent.name} took too long to answer. Please try again."
        ) from None
    except AgentError as error:
        logging.warning("Agent %s failed: %s", agent_id, error)
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"{agent.name} couldn't answer: {error}") from None

    return Reply(**vars(reply))
