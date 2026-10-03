# function_app

Azure Functions app (Python 3.14, v2 programming model).

- `website/backend/function_app.py` is the entry point Azure loads. It only wires things together.
- `website/backend/api/` is a FastAPI app that handles **every** HTTP request. Endpoints live in `website/backend/api/routers/`.
- `website/backend/agents/` lists the agents the website can talk to and how to reach each one (see "Agents" below).
- `website/backend/triggers/` is for non-HTTP triggers (timers, queues, ...).
- `website/frontend/` is the website (Vue 3 + Vite). Its build is served at `/` by the same Function App.

### Adding an endpoint

1. Create `website/backend/api/routers/<name>.py` with `router = APIRouter()` and your endpoints (copy `hello.py`).
2. In `website/backend/api/main.py`, import it and add `<name>.router` to `ROUTERS`. It is served under `/api`.

`website/backend/host.json` sets `routePrefix` to `""` so FastAPI sees the full URL and decides the `/api` prefix itself.
That leaves `/` free for the website. FastAPI's interactive docs are at `/docs`.

## Agents

The website chats with one agent at a time. Today that's the **Fossils** Genie Agent; more Genie Agents
and Microsoft Foundry agents can be added without touching the API or the website code.

- `GET /api/agents` lists the agents. `POST /api/agents/<id>/messages` with
  `{"question": "...", "conversation_id": null}` asks one. Pass the `conversation_id` from the reply to ask a follow-up.
- **Add a Genie Agent:** add an `AgentInfo` to `AGENTS` in `website/backend/agents/registry.py`
  (`provider="genie"`, `provider_target` = the Genie Agent's exact title). The service principal needs access to it.
- **Add a new kind of agent** (e.g. Microsoft Foundry): write a provider module next to
  `website/backend/agents/genie_provider.py` that returns an `AgentReply`, add it to `PROVIDERS` in `registry.py`,
  and add its labels to `website/frontend/src/lib/config.js`.

## Folder layout

```
website/             open this folder in VS Code; run npm start / npm run dev / npm run check here
  backend/           the Function App (everything Azure runs and deploys)
  frontend/          the website UI (Vue 3 + Vite); builds into backend/static/
  scripts/run.js     runs the backend and frontend together (used by npm start / npm run dev)
databricks/          code that runs ON Databricks (added when needed)
  genie/             Genie Agent config export/deploy scripts + version-controlled config
data/                downloaded source data (not committed)
docs/                notes and how-tos (e.g. Databricks setup)
```

See [docs/history/2026-09-26-reorganizing-into-website-and-databricks.md](docs/history/2026-09-26-reorganizing-into-website-and-databricks.md) for why it's laid out this way
(and [docs/history/2026-09-24-reorganizing-into-backend-and-frontend.md](docs/history/2026-09-24-reorganizing-into-backend-and-frontend.md) for the step before it).

## How it fits together

What happens when someone asks the Fossils agent a question on the website:

```
Browser                              website/frontend/src/
  QuestionComposer.vue  (the question box)
    -> App.vue           (the page; keeps the state)
    -> lib/conversations.js  (adds the question to the conversation)
    -> lib/api.js        POST /api/agents/fossils/messages  {question, conversation_id}
                                                  |
Function App (Azure, or locally on :7071)         v      website/backend/
  function_app.py        (Azure's entry point; hands every request to FastAPI)
    -> api/routers/agents.py   (the /api/agents endpoints)
    -> agents/registry.py      (which agent is "fossils", and which provider answers for it)
    -> agents/genie_provider.py   (the "genie" provider)
    -> integrations/databricks_client/genie_client.py   (asks Databricks and waits)
                                                  |
Databricks                                        v
  Fossils Genie Agent -> writes SQL -> runs it on the SQL warehouse -> answer + rows
```

The answer goes back up the same path as an `AgentReply` (text, SQL, rows, suggested questions), and
`AgentAnswer.vue` shows it. The same Function App also serves the website itself at `/`.

**Learn the words and the frontend code:**

- [docs/glossary-agents.md](docs/glossary-agents.md): the website's words (agent, provider, exchange, demo mode, ...)
- [docs/glossary-genie.md](docs/glossary-genie.md): Databricks Genie's words (Genie Agent, space ID, conversation, ...)
- [docs/vue-basics.md](docs/vue-basics.md): how to read the `.vue` files, with no Vue knowledge needed

## Files you never edit by hand

These are created by tools. Leave them alone (and don't worry about understanding them):

| File or folder | Made by | Notes |
|---|---|---|
| `package-lock.json` (in `website/`, `backend/`, `frontend/`) | `npm install` | Records the exact package versions, so everyone gets the same ones. **Commit it.** |
| `node_modules/` | `npm install` | The downloaded Node packages. Not committed. |
| `website/backend/.venv/` | `python -m venv` | The Python packages. Not committed. |
| `website/backend/static/` | `npm run build` / `npm start` | The built website. Rebuilt every time. Not committed. |
| `__pycache__/` | Python | Python's speed-up files. Not committed. |
| `.azurite/` | Azurite | The local storage emulator's data. Not committed. |
| `databricks/genie/fossils_space.json` | `export_genie.py` | Change the dev agent in Databricks and export instead. **Commit it.** |

## Requirements

- **Python 3.14** (pinned in `website/backend/.python-version`)
- **Node.js LTS** (for Azure Functions Core Tools, Azurite and the frontend build)
- VS Code with the recommended extensions (prompted on open)

## Setup (Mac and Windows)

Do this once, in a terminal in the `website/` folder. A new VS Code terminal already opens there (the
prompt ends in `website %`); from the repository's top folder, type `cd website` first.

```bash
# 1. The Python environment, in website/backend/
cd backend
python3.14 -m venv .venv          # Windows: py -3.14 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
npm install -g azure-functions-core-tools@4   # needed for F5 in VS Code

# 2. All the Node packages (Core Tools, Azurite, the website, Pyright), from website/
cd ..                             # go up from website/backend/ to website/
npm run setup
```

When it worked, the last lines say `found 0 vulnerabilities` (or list a few to review; never run
`npm audit fix --force`). Run `npm run setup` again whenever a `package.json` changes. It works from
`website/` or `website/backend/`.

Create `website/backend/local.settings.json` (not committed):

```json
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": ""
  }
}
```

## Run locally

Full walkthrough: [docs/running-and-deploying.md](docs/running-and-deploying.md). In short, everything runs
from `website/` (or `website/backend/`, which works the same) with one command. No need to activate the venv first: the commands use
`backend/.venv` themselves. Ctrl+C stops everything.

| Command | What it does | Open |
|---|---|---|
| `npm start` | Builds the website with Vite, then starts the Function App, which serves the website **and** the API, exactly like Azure does | http://localhost:7071 |
| `npm run dev` | Starts the Function App and the Vite dev server side by side. The page reloads on every save; `/api` calls go to the Function App | http://localhost:5173 |
| `npm run build` | Only builds the website (into `backend/static/`) | |
| `npm run check` | Type-checks the Python code (see below) | |

Use `npm run dev` while working on the website, and `npm start` to try the real setup before pushing.
If the Function App isn't running, the website shows a saved sample conversation instead of failing.

Other ways to run things:

- **VS Code:** press F5 to start the Function App with the debugger attached (backend only; run the task
  "frontend: dev" for the website, or `npm run build` first to have it served at http://localhost:7071).
- Test the API: http://localhost:7071/api/hello?name=World, or the interactive docs at http://localhost:7071/docs
- Run a single backend script from `website/` as a module, e.g. `python -m integrations.databricks_client.test_connection`
  (VS Code terminals set `PYTHONPATH=backend` so imports resolve; elsewhere, set it yourself)
- Ask any Genie Agent a question (by title or space ID):
  `python -m integrations.databricks_client.ask_genie --agent "Fossils" "How many fossils are there?"`
  (add `--conversation-id <id>` for a follow-up). Needs the Databricks setup below.

### Type-checking the Python code

`npm run check` runs Pyright, the same checker VS Code's Pylance uses, with the same settings
(`website/pyrightconfig.json`). So it reports exactly the problems VS Code underlines, including in files
that aren't open. Run it before committing Python changes.

### Azurite (local storage emulator)

Every Function App has a **storage account** for its own bookkeeping (setting `AzureWebJobsStorage`).
Locally, **Azurite** stands in for it. Without one, the Function App prints an "Unhealthy ... storage"
warning every 30 seconds (harmless for this app, which only answers web requests, but noisy).

**`npm start` and `npm run dev` start Azurite for you** when `AzureWebJobsStorage` in
`website/backend/local.settings.json` is empty or `"UseDevelopmentStorage=true"`, and stop it again with Ctrl+C.
Its files go in `website/backend/.azurite/` (not committed). With a real storage account there, Azurite isn't started.
To run it on its own: `npm run azurite` in `website/backend/`.

## Azure (deploying)

**Pushing to `main` deploys automatically.** GitHub builds the app (Python code + website) and uploads it to
the Function App `function-one`, which runs on the **Flex Consumption** plan with **Python 3.14**. Only pushes
that change `website/` or `.github/workflows/` start a deploy. Watch it in the repository's **Actions** tab.

Open the deployed website with the app's key, URL-encoded:
`https://function-one-b8efbyffc8hwcadx.eastus2-01.azurewebsites.net/?code=<encoded key>`.
**How to find and encode the key:** [docs/running-and-deploying.md](docs/running-and-deploying.md), part 3, step 6.
The website passes the key on to its `/api` calls.

**[docs/running-and-deploying.md](docs/running-and-deploying.md)** explains step by step:
running it locally, how a push becomes a deploy, and how to set up the Function App in Azure from scratch.

Never run `npm audit fix --force` (it downgrades Core Tools to v3).

## Databricks setup

The backend logs in to Databricks as a service principal. To create it, put its credentials in
`local.settings.json`, and grant the permissions each Genie Agent needs, follow
[docs/databricks-service-principal-setup.md](docs/databricks-service-principal-setup.md).

## Genie Agent (config as code)

Genie configuration is version-controlled. Changes are developed in a dev agent (`Fossils (dev)`),
exported to `databricks/genie/fossils_space.json` for review in Git, and deployed to production
(`Fossils`) from Git. Production is never edited by hand.

Copy `databricks/genie/genie_config.json.example` to `databricks/genie/genie_config.json` and fill in your space
IDs (the 32-character hex strings in the agent URL, `.../genie/rooms/<space_id>`). The real config is gitignored —
space IDs aren't secrets, but they're specific to your workspace.

**Version-controlled:** agent config (tables, instructions, sample questions, SQL functions, join specs)
and benchmark questions. **Not version-controlled:** warehouse, permissions, benchmark run results,
and conversations.

### Export (dev -> Git)

```bash
# On the Mac (one-time auth):
databricks auth login --host https://<workspace-url> --profile fossils

# Export the dev agent's config:
python databricks/genie/export_genie.py --profile fossils

# Review, commit, and push:
git diff databricks/genie/fossils_space.json
git add databricks/genie/fossils_space.json && git commit -m "Genie: ..." && git push
```

### Deploy (Git -> production)

```bash
# Preview what would change:
python databricks/genie/deploy_genie.py --profile fossils --dry-run

# Deploy to production:
python databricks/genie/deploy_genie.py --profile fossils
```

Or from Databricks: open `databricks/genie/Genie Sync` and run the export cell, commit and push
via the Git folder, then run the deploy cell.

> **Possible next step:** run benchmarks via the API (`genie_create_eval_run` in the SDK) to
> automate post-deploy verification. For now, run benchmarks manually in the UI.
