# Glossary: agents on the website

Words used for the website's chat and the code behind it. These work the same whatever service an agent
runs on (Databricks Genie today, Microsoft Foundry later). For Genie's own words, see
[glossary-genie.md](glossary-genie.md).

| Term | What it means here |
|---|---|
| **Agent** | Anything the website can chat with. Each one is an `AgentInfo` entry in `website/backend/agents/registry.py` with an `id` (`fossils`), a display `name`, a `description` and starter questions. |
| **Provider** | The kind of service an agent runs on, and the code that talks to it. `"genie"` is the only provider today (`genie_provider.py`). A Microsoft Foundry agent would get a `"foundry"` provider. Each provider has one job: take a question, return an `AgentReply`. |
| **`provider_target`** | What the provider needs to find the agent. For Genie it's the Genie Agent's exact title (`"Fossils"`). |
| **Registry** | `registry.py`: the list of agents (`AGENTS`) and providers (`PROVIDERS`). Adding an agent means adding one entry there. |
| **`AgentReply`** | One answer, in the same shape for every provider: the text, plus SQL, columns, rows and suggested questions when the agent has them. It's what the API sends to the website. |
| **Microsoft Foundry** | Microsoft's platform for building AI agents. Planned as the second kind of agent. |
| **Conversation** | All the questions and answers with one agent. The website keeps one per agent, so switching agents loses nothing. **New conversation** starts over. |
| **`conversation_id`** | The ID an agent gives a conversation. The website sends it back with each follow-up so the agent remembers the context. |
| **Exchange** | One question plus its answer (or its error), shown as one numbered entry ("No. 01"). Code: `src/lib/conversations.js`. |
| **Starter questions** | Example questions shown before the first question, set per agent in `registry.py`. |
| **Suggested questions** | Follow-ups the agent proposes after an answer ("Ask next"). |
| **Demo mode** | What the website shows when it can't reach the backend: a saved sample conversation (`src/lib/demo.js`) with a notice at the top. It lets the design be shown without Databricks. |
| **Live mode** | The normal case: questions go to the real agents through the API. |
| **API** | The backend's web addresses the website calls: `GET /api/agents` (list the agents) and `POST /api/agents/<id>/messages` (ask one). Code: `website/backend/api/routers/agents.py`. |
| **Function key** | The password-like code Azure requires on every request to the Function App, passed as `?code=...` in the URL. The website passes it on to its API calls. |
| **Backend / Frontend** | Backend: the Python code that runs on the server (`website/backend/`). Frontend: the website that runs in the browser (`website/frontend/`). |
