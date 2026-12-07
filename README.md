# function_app

A website where you ask questions about fossils in plain English and get answers from the data.
The answers come from a **Genie Agent** in Databricks. The website and its API run as one Azure Function App.

## Run the website on your computer

Follow these steps in order. Steps 1 to 4 are done **once**; after that, you only need step 5.

### Step 1: Install three programs (once)

| Program | Get it from | To check it worked, type this in a terminal | You should see |
|---|---|---|---|
| Python 3.14 | https://www.python.org/downloads/ | `python3.14 --version` (Windows: `py -3.14 --version`) | `Python 3.14.` and a number |
| Node.js (the "LTS" version) | https://nodejs.org/ | `node --version` | `v` and a number |
| VS Code | https://code.visualstudio.com/ | | |

### Step 2: Open the `website` folder in VS Code (once)

In VS Code, choose **File > Open Folder...** and pick the `website` folder inside this project.
If VS Code asks to install recommended extensions, say yes.

Open a terminal with **Terminal > New Terminal**. It starts in the `website` folder: the line you type
on ends in `website %`. **Type every command below in this terminal.**

### Step 3: Install the packages (once)

Copy and paste these lines, one at a time:

```bash
cd backend
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd ..
npm run setup
```

On Windows, use `py -3.14 -m venv .venv` and `.venv\Scripts\activate` for the second and third lines.

**It worked when** the last lines say `found 0 vulnerabilities`, or list a few vulnerabilities. Those are
fine (they're in tools that only run on your computer). **Never** run `npm audit fix --force`: it breaks the app.

### Step 4: Create the settings file (once)

Create a new file named `local.settings.json` inside `website/backend/` and paste this into it:

```json
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": "",
    "DATABRICKS_HOST": "https://<your-workspace>.cloud.databricks.com",
    "DATABRICKS_CLIENT_ID": "<service principal application ID>",
    "DATABRICKS_CLIENT_SECRET": "<service principal secret>"
  }
}
```

Replace the three `<...>` values with your Databricks login details. Where to find them:
[docs/databricks-service-principal-setup.md](docs/databricks-service-principal-setup.md).
Without them the website still opens, but every question gets an error saying the login is missing.

This file holds passwords, so Git ignores it. Never commit or share it.

### Step 5: Start the website (every time)

**First, make sure your terminal is inside the `website` folder.** The line you type on must end in
`website %`. If it ends in `function_app %` (the project's top folder), type `cd website` first.
Then type:

```bash
npm start
```

If you run it in the wrong folder, you'll see `npm error enoent Could not read package.json`.
That just means "there's no list of commands here". Type `cd website` and try again.

> **Why `npm`, if most of this project is Python?**
>
> `npm` is best known for installing JavaScript packages, but it does a second job too: it **runs
> commands that are saved in a file named `package.json`**. Think of `package.json` as a list of
> shortcuts. `npm start` means "look in the `package.json` in *this* folder and run the command saved
> under the name `start`". That's also why the folder matters: `npm` only looks in the folder your
> terminal is in, and this project's list of commands is in `website/package.json`.
> (`website/backend/` also has one that forwards to it, so `npm start` works there too.)
>
> The `start` shortcut runs [website/scripts/run.js](website/scripts/run.js), which does everything for you:
>
> 1. Builds the website's pages (the frontend, written in JavaScript).
> 2. Starts Azurite, a free stand-in for Azure's storage, which the Function App expects to have
>    (only when the settings file from step 4 doesn't name a real storage account, which is the usual case).
> 3. Starts the Python Function App (the backend), using the Python environment from step 3. It serves
>    both the website and the API, the same way Azure does.
>
> Without it, you'd type three or four commands in different folders and terminals yourself.
> `npm` is used because it's already installed with Node.js (which the frontend needs anyway), and
> because the Azure Functions tools (`func`) and Azurite are themselves `npm` packages. So `npm` is
> just the launcher here. The Python code still runs in Python.

Wait until the terminal stops scrolling and shows a line ending in `http://localhost:7071//{*route}`.
Then open **http://localhost:7071** in your browser. That's it.

Answers can take up to a minute to arrive.

**To stop it,** click in the terminal and press **Ctrl+C**.

### Changing the website's look or text?

Use `npm run dev` instead of `npm start`, and open **http://localhost:5173**. The page then updates by itself
every time you save a file. Stop it with Ctrl+C as well.

### If something goes wrong

| What you see | What to do |
|---|---|
| `command not found: python3.14` | Python 3.14 isn't installed. Do step 1. |
| `command not found: npm` | Node.js isn't installed. Do step 1, then close and reopen VS Code. |
| The page shows a **sample conversation** with a notice at the top | The app behind the website isn't running. Look in the terminal for a red error message. |
| Every question gets an error about Databricks | The Databricks values in step 4 are missing or wrong. |
| `{"detail":"Not Found"}` or "The website hasn't been built yet" | The app was started some other way (for example with F5). Press Ctrl+C and run `npm start`. |
| You changed a `package.json`, or pulled new changes | Run `npm run setup` again. |

Other messages that look scary but are harmless, plus more detail on running and deploying:
[docs/running-and-deploying.md](docs/running-and-deploying.md).

## How the code is organized

The app is an Azure Functions app (Python 3.14, v2 programming model).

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

## More ways to run things

All commands run from `website/` (or `website/backend/`, which works the same). You don't need to activate
the venv first: the commands use `backend/.venv` themselves.

| Command | What it does | Open |
|---|---|---|
| `npm start` | Builds the website with Vite, then starts the Function App, which serves the website **and** the API, exactly like Azure does | http://localhost:7071 |
| `npm run dev` | Starts the Function App and the Vite dev server side by side. The page reloads on every save; `/api` calls go to the Function App | http://localhost:5173 |
| `npm run build` | Only builds the website (into `backend/static/`) | |
| `npm run check` | Type-checks the Python code (see below) | |

- **VS Code debugger:** press F5 to start the Function App with the debugger attached (backend only; run the task
  "frontend: dev" for the website, or `npm run build` first to have it served at http://localhost:7071).
  F5 needs Core Tools installed globally once: `npm install -g azure-functions-core-tools@4`.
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
