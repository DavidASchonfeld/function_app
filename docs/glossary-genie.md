# Glossary: Databricks Genie

Words I use in this repo for Databricks Genie. For the website's own words (agent, provider,
exchange, ...), see [glossary-agents.md](glossary-agents.md).

| Term | What it means here |
|---|---|
| **Genie Agent** | A Databricks feature that answers plain-English questions about tables by writing and running SQL. Mine is called **Fossils**. Databricks used to call these "Genie spaces". |
| **space / `space_id`** | The old name, which the Databricks API and SDK still use. `space_id` is a Genie Agent's ID: the 32-character code in its URL (`.../genie/rooms/<space_id>`). In code I keep the SDK's name; everywhere else I say "Genie Agent". |
| **Fossils / Fossils (dev)** | Two copies of the same agent. `Fossils (dev)` is where changes are tried out in the Databricks UI. `Fossils` is production: the website uses it, and it's only changed by deploying from Git. See the README section "Genie Agent (config as code)". |
| **Agent config** | Everything that defines an agent: its tables, instructions, sample questions, SQL functions and joins. Saved in Git as `databricks/genie/fossils_space.json`. |
| **Export / Deploy** | Export copies the dev agent's config into Git (`export_genie.py`). Deploy copies the config in Git onto the production agent (`deploy_genie.py`). |
| **Benchmark** | A list of test questions with known right answers, run in the Databricks UI to check an agent still answers well after a change. |
| **Conversation** | A thread of questions with one agent. Genie remembers earlier questions in the same conversation, so follow-ups like "and in Canada?" work. Identified by a `conversation_id`. |
| **Message** | One question in a conversation, plus everything Genie sends back for it. |
| **Attachment** | A part of Genie's answer to a message: the written reply, the SQL query it ran, or suggested follow-up questions. `GenieClient` collects them into one `GenieAnswer`. |
| **Query result** | The rows the SQL query returned. Fetched separately from the message (`_fetch_query_result` in `genie_client.py`). |
| **SQL warehouse** | The Databricks compute that runs Genie's SQL. Each agent is set to use one. |
| **Service principal** | A non-human Databricks account. The website signs in to Databricks as one, so it needs its own permissions on each agent: see [databricks-service-principal-setup.md](databricks-service-principal-setup.md). |
| **Can Run / Can Use / SELECT** | The permissions the service principal needs: *Can Run* on the agent, *Can Use* on its SQL warehouse, *SELECT* on its tables. Genie runs each question as whoever asks it, so all three are needed. |
| **SDK** | The `databricks-sdk` Python package. My code talks to Databricks through it (`WorkspaceClient().genie`). |

## Where Genie lives in the code

- `website/backend/integrations/databricks_client/genie_client.py`: asks any Genie Agent a question and
  waits for the answer. Knows nothing about the website.
- `website/backend/integrations/databricks_client/ask_genie.py`: ask a question from the terminal.
- `website/backend/agents/genie_provider.py`: connects `genie_client.py` to the website's agent list.
- `databricks/genie/`: export and deploy the agent config.
