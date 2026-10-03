# Reorganizing into website/ and databricks/

The repo now has two main parts: the website and the Databricks code. Each part has its own folder.

This is the second reorganization. The first one moved the Function App into `backend/` (see [2026-09-24-reorganizing-into-backend-and-frontend.md](2026-09-24-reorganizing-into-backend-and-frontend.md)).

## The new layout

```
function_app/                  the Git repo (.git is here)
    .github/workflows/         deploy workflow (GitHub requires it here)
    .gitignore                 rules for the whole repo
    README.md
    docs/                      notes like this one
    data/                      downloaded data, not committed
    databricks/                code that runs in Databricks (create it when needed)
    website/                   open this folder in VS Code
        .vscode/               VS Code settings
        .gitignore             rules for Python, Azure Functions and Node
        frontend/              the website pages (Vue later)
        backend/               the Azure Function App
            function_app.py    Azure starts the app here
            host.json
            requirements.txt
            api/               FastAPI code
            triggers/          timer and queue "Azure Functions"
            core/
            integrations/
                databricks_client/   code that connects to Databricks
            local.settings.json      secrets, not committed
            .venv/                   not committed
```

## Why it's organized this way

### Website and Databricks are separate
The website runs in Azure. The Databricks code runs in Databricks (as in, the actual Databricks.com website). They are deployed in different ways, so they live in different folders.

The frontend and backend are both inside `website/` because they will be deployed together.

### One repo instead of two
Both parts stay in one Git repo because they depend on each other. The website shows data that the Databricks jobs create. If a table changes, both sides can be updated in the same commit.

The deploy workflow only runs when something in `website/` changes, so editing Databricks code does not redeploy the website.

Two repos would make sense if different teams owned each part. That isn't the case here.

### Two folders about Databricks
They hold different kinds of code:

| Folder | Contents | Runs in |
|---|---|---|
| `databricks/` | notebooks, jobs, pipelines | Databricks |
| `website/backend/integrations/databricks_client/` | code the website uses to read from Databricks | Azure, as part of the website |

The connection code does not need its own deploy. It goes to Azure with the rest of the backend. The Databricks login details go in `local.settings.json` on your computer and in the Function App's environment variables in Azure. They never go in Git.

The folder was renamed from `Databricks` to `databricks_client` for two reasons:
- Python folder names should be lowercase. Mac doesn't care about upper or lower case in file names, but Azure (Linux) does. A mismatch works on the Mac and then breaks in Azure.
- The official Databricks Python library is already called `databricks`. Using a different name avoids a conflict.

### FastAPI is kept separate from the Azure code
`backend/` is the Function App. Azure needs `function_app.py` and `host.json` directly inside it.

`api/` only contains FastAPI code. `function_app.py` connects FastAPI to Azure. Keeping Azure code out of `api/` means FastAPI can also run on its own for quick testing:
```bash
cd website/backend
uvicorn api.main:app
```

Other Azure functions, like timers, go in `triggers/`.

## Opening the project in VS Code
Open the `website/` folder (File > Open Folder). That gives you the frontend and backend in one window.

The Git repo is one folder above `website/`. A setting in `website/.vscode/settings.json` tells VS Code to find it there automatically (see below). Source Control still shows changes from the whole repo, including `databricks/` and `docs/`.

Never run `git init` inside `website/` or `frontend/`. That would create a second repo inside this one, and Git would stop tracking those files. After creating the Vue project, check that there is no `frontend/.git` folder.

## What was moved

| From | To |
|---|---|
| `backend/` | `website/backend/` |
| `frontend/` | `website/frontend/` |
| `.vscode/` | `website/.vscode/` |
| `.gitignore` | `website/.gitignore` (a new `.gitignore` was added at the root) |
| `backend/integrations/Databricks/` | `website/backend/integrations/databricks_client/` |

`data/` is new. It holds the Smithsonian downloads and is not committed.

The folders were moved in Finder, so Git first sees them as deleted files plus new files. After running `git add -A`, Git recognizes them as moves and keeps each file's history.

## What was changed

### Deploy workflow
File: `.github/workflows/main_function-one.yml`

The workflow still pointed to `backend/`, so the next deploy would have failed. Two lines changed:

```yaml
working-directory: website/backend      # was: backend
```
```yaml
path: website/backend/release.zip       # was: backend/release.zip
```

The build runs inside `website/backend/` so the zip file has `host.json` and `function_app.py` at the top level. If the zip had a `website/backend/` folder inside it, Azure wouldn't find the app.

The upload step needs the full path because `working-directory` only applies to `run:` steps, not to `uses:` steps.

A `paths:` filter was also added, so the workflow only runs when the website or the workflow itself changes:
```yaml
on:
  push:
    branches:
      - main
    paths:
      - 'website/**'
      - '.github/workflows/**'
```
You can still start a deploy by hand from the Actions tab on GitHub.

### .gitignore at the root
This file is new. It holds rules that apply to the whole repo:
```gitignore
/data/
.env
.DS_Store
Thumbs.db
```

It was needed because the old rule for the data folder (`data/Smithsonian/`) moved into `website/.gitignore`. A rule like that only works relative to the folder its `.gitignore` is in, so it stopped matching the real `data/` folder. Without the new file, the data would have been committed.

The rule is `/data/` rather than `data/`:
- `/data/` ignores only the `data/` folder at the top of the repo.
- `data/` would ignore every folder named `data`, anywhere. A future `website/backend/data/` folder with files you want to keep would be ignored by mistake.

### website/.gitignore
The old `data/Smithsonian/` rule was removed, since the root file now handles it. The other rules (`.venv/`, `local.settings.json`, `__pycache__/` and so on) still work, because they match at any depth.

### website/.vscode/settings.json
None of the paths needed to change. `.vscode/` and `backend/` are still next to each other, just one level deeper.

One line was added so VS Code finds the Git repo in the parent folder without asking every time:
```jsonc
"git.openRepositoryInParentFolders": "always",
```

Some comments were also updated to describe the new layout.

`tasks.json` and `launch.json` did not need any changes.

### Python imports
Three imports were changed during the move and had to be put back. VS Code had wrongly changed them: when you move Python files in VS Code, it offers to update the imports.

| File | Correct | What it was changed to |
|---|---|---|
| `function_app.py` | `from api.main import fastapi_app` | `from backend.api.main import ...` |
| `api/main.py` | `from api.routers import hello` | `from website.backend.api.routers import ...` |
| `integrations/databricks_client/test_connection.py` | `from core.local_settings import load_local_settings` | `from website.backend.core.local_settings import ...` |

In Azure, the contents of `backend/` are the top level of the app. There is no `website` or `backend` folder there, so those imports would fail.

The rule: always write imports as if `website/backend/` were the top folder. If VS Code offers to update imports after moving files, say no.

### Virtual environment
The `.venv` folder was deleted and created again. A virtual environment only works in the folder where it was created. After the move, it was still looking for the old `backend/.venv` path.

To recreate it (also needed on any other computer):
```bash
cd website/backend
rm -rf .venv
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
On Windows, use `py -3.14 -m venv .venv` and `.venv\Scripts\activate`.

### Smaller changes
- `test_connection.py` and `settings.json`: the comment explaining how to run the script now says `python -m integrations.databricks_client.test_connection`.
- `website/backend/.funcignore`: a comment was updated. The rules did not change.
- `README.md` and `docs/Instructions for Initializing.md`: paths now say `website/backend/`.

## Testing checklist

Already tested:
- `func start` in `website/backend/` works, and http://localhost:7071/api/hello?name=World shows `Hello, World!`.
- The `data/` folder and `local.settings.json` are ignored by Git.

Still to do:
1. In VS Code, open `website/`, run "Python: Select Interpreter" and choose `backend/.venv`.
2. Press F5 and check that the debugger starts.
3. Run the Databricks connection test from `website/backend/`:
   ```bash
   python -m integrations.databricks_client.test_connection
   ```
4. Run `git add -A`, then `git status`. The moved files should show as `renamed`, and nothing in `data/` should appear.
5. Commit and push to `main`. On GitHub, open the Actions tab and wait for the deploy to succeed. Then test https://function-one.azurewebsites.net/api/hello?code=YOUR_FUNCTION_KEY. If the deploy succeeds but Azure shows no functions, check the `working-directory` line in the workflow.
6. Later, push a change that only touches `docs/`. The deploy should not run.
