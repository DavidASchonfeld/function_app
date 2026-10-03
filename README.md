# function_app

Azure Functions app (Python 3.14, v2 programming model).

- `website/backend/function_app.py` is the entry point Azure loads. It only wires things together.
- `website/backend/api/` is a FastAPI app that handles **every** HTTP request. Endpoints live in `website/backend/api/routers/`.
- `website/backend/triggers/` is for non-HTTP triggers (timers, queues, ...).

### Adding an endpoint

1. Create `website/backend/api/routers/<name>.py` with `router = APIRouter()` and your endpoints (copy `hello.py`).
2. In `website/backend/api/main.py`, import it and add `<name>.router` to `ROUTERS`. It is served under `/api`.

`website/backend/host.json` sets `routePrefix` to `""` so FastAPI sees the full URL and decides the `/api` prefix itself.
That leaves `/` free for serving the frontend later. FastAPI's interactive docs are at `/docs`.

## Folder layout

```
website/             open this folder in VS Code
  backend/           the Function App (everything Azure runs and deploys)
  frontend/          the website UI (HTML/CSS/JS now, Vue later)
databricks/          code that runs ON Databricks (added when needed)
  genie/             Genie Agent config export/deploy scripts + version-controlled config
data/                downloaded source data (not committed)
docs/                notes and how-tos (e.g. Databricks setup)
```

See [docs/reorganizing-into-website-and-databricks.md](docs/reorganizing-into-website-and-databricks.md) for why it's laid out this way
(and [docs/reorganizing-into-backend-and-frontend.md](docs/reorganizing-into-backend-and-frontend.md) for the step before it).

## Requirements

- **Python 3.14** (pinned in `website/backend/.python-version`)
- **Node.js LTS** (for Azure Functions Core Tools and Azurite)
- VS Code with the recommended extensions (prompted on open)

## Setup (Mac and Windows)

Run everything from `website/backend/`:

```bash
cd website/backend
python3.14 -m venv .venv          # Windows: py -3.14 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
npm install                       # installs Core Tools + Azurite (pinned)
npm install -g azure-functions-core-tools@4   # needed for F5 in VS Code
```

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

- **VS Code:** press F5
- **Terminal:** `cd website/backend`, then `npm start`
- Test: http://localhost:7071/api/hello?name=World
- Run a single backend script from `website/` as a module, e.g. `python -m integrations.databricks_client.test_connection`
  (VS Code terminals set `PYTHONPATH=backend` so imports resolve; elsewhere, set it yourself)
- Ask any Genie Agent a question (by title or space ID):
  `python -m integrations.databricks_client.ask_genie --agent "Fossils" "How many fossils are there?"`
  (add `--conversation-id <id>` for a follow-up). Needs the Databricks setup below.

### Azurite (local storage emulator)

Only needed locally, and only for triggers that use storage (queue, blob, timer, durable).
HTTP-only functions don't need it.

1. Set `"AzureWebJobsStorage": "UseDevelopmentStorage=true"` in `website/backend/local.settings.json`
2. Run `npm run azurite` from `website/backend/` in a second terminal, then start the app

## Azure

Create the Function App on the **Flex Consumption** plan with **Python 3.14**.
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
