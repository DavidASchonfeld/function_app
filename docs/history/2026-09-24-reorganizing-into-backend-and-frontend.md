# Reorganizing into backend/ and frontend/

## Why
Before this change the repo root held about 30 items: app code, Node files, the virtual environment, Azurite's storage files and notes. Now each part has its own folder:

```
function_app/
├── .github/workflows/   deploy workflow (GitHub only looks here, so it can't move)
├── .vscode/             VS Code settings (must be at the root of the opened folder)
├── backend/             the Function App: everything Azure runs
│   ├── function_app.py, host.json, requirements.txt, .funcignore, .python-version
│   ├── package.json, package-lock.json, node_modules/   (Core Tools + Azurite)
│   ├── local.settings.json   (not committed)
│   ├── .venv/                (not committed)
│   └── .azurite/             (not committed)
├── frontend/            the website
├── docs/                notes like this one
├── .gitignore
└── README.md
```

**Rule of thumb:** a file goes in `backend/` if the Function App needs it to run or deploy. Only files that a tool requires at the repo root stay there.

## What moved
| Item | From | To |
|---|---|---|
| App files (`function_app.py`, `host.json`, `requirements.txt`, `.funcignore`, `.python-version`) | root | `backend/` |
| Node files (`package.json`, `package-lock.json`, `node_modules/`) | root | `backend/` |
| `local.settings.json`, `.azurite/` | root | `backend/` |
| `.venv/` | root | **recreated** in `backend/` (see below) |
| Notes (`Instructions for Initializing.md`, other `.md` notes, `documents/history/`) | root | `docs/` |
| `__azurite_db_*.json`, `__blobstorage__/`, `__queuestorage__/`, `__pycache__/` | root | **deleted** (generated clutter) |

Use `git mv` for tracked files so Git records them as moves, not as deletes plus new files.

**Don't move a `.venv`. Recreate it.** A virtual environment stores the absolute path it was created at, so a moved one breaks. Delete it and rebuild it in its new home:
```bash
cd backend
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## What had to change so it still runs
Every tool that assumed "the app is at the root" needs to be told about `backend/`. Each change has a comment next to it in the file.

**1. Deploy workflow** (`.github/workflows/main_function-one.yml`)
- `defaults.run.working-directory: backend` on the build job, so `pip install` and `zip` run inside `backend/`. The zip therefore contains the *contents* of `backend/`, with `function_app.py` at the top of the zip, which is where Azure expects it.
- The upload step's path became `backend/release.zip`. `working-directory` only applies to `run:` steps, not to `uses:` steps.
- `AZURE_FUNCTIONAPP_PACKAGE_PATH` **stays `'.'`**. The deploy job never checks out the repo. It only unzips `release.zip`, so `.` there already is the app.

**2. VS Code settings** (`.vscode/settings.json`)
- `azureFunctions.projectSubpath: "backend"` tells the Azure Functions extension where the project is.
- `azureFunctions.deploySubpath: "backend"` means right-click deploys upload `backend/`.
- `azureFunctions.pythonVenv` stays `".venv"` because it's relative to the project folder (`backend/`).
- `python.defaultInterpreterPath` now points to `backend/.venv`.
- `azurite.location: "backend/.azurite"` makes the Azurite extension stop writing its files into the root.

**3. VS Code tasks** (`.vscode/tasks.json`)
- Each task got `"options": { "cwd": "${workspaceFolder}/backend" }`, so F5 runs `func host start` and `pip install` from `backend/`.

**4. `.funcignore`**
- `.git/` and `.vscode/` were removed from the list. They're no longer inside `backend/`, so there's nothing there to ignore.

**5. `.gitignore`**
- No changes needed. Patterns like `.venv/` have no leading `/`, so they match in any folder.

**6. Docs**
- `README.md` and `docs/Instructions for Initializing.md` now say to run commands from `backend/`.

## How to check it still works
1. **Locally (terminal):** `cd backend`, `source .venv/bin/activate`, `npm start`, then open http://localhost:7071/api/hello?name=World and look for `Hello, World!`.
2. **Locally (VS Code):** press F5. The tasks should run in `backend/` and the debugger should attach.
3. **Azure:** push to `main`, open the repo's **Actions** tab on GitHub, and wait for a green run. Then call `https://function-one.azurewebsites.net/api/hello?code=<function key>`. The function key is under Function App → Functions → hello → Function Keys.
4. **If the deploy "succeeds" but no functions show up in Azure,** the zip almost certainly has an extra `backend/` folder level inside it. Check that the build job's `working-directory` is set.

## Later: serving frontend/ from the same Function App
Only `backend/` is deployed, so Azure never sees `frontend/` directly. When the website exists, the build job must copy it into the package before zipping, for example:
```yaml
- name: Add website to the package
  run: cp -r ../frontend static   # runs in backend/, so frontend ends up at backend/static
```
FastAPI then serves that folder (`app.mount("/", StaticFiles(directory="static", html=True))`). With Vue/Vite, copy the build output (`frontend/dist`) instead of the raw source.
