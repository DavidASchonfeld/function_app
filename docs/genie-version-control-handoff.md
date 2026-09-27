# Handoff: Version-control the "Fossils" Genie Agent (export + deploy scripts)

**For:** the Databricks Assistant (agent mode), working inside David's Databricks Free Edition
workspace, in the Git folder for the `function_app` GitHub repo.

**What to build:** two small Python scripts plus one small helper module, one config file, one
runner notebook, and a README section. Together they let David version-control his Genie Agent
configuration in Git and deploy it from Git.

**Who the code is for:** David is a beginner building a portfolio. The code must be best practice,
modular ("plug and play"), easy to maintain and easy to read. **Every line or small group of lines
gets a short comment saying what it does and why** (style rules in section 8).

---

## 1. Background

- **Workspace:** Databricks Free Edition. Serverless only, with a daily fair-use quota, so keep API
  calls few and cheap.
- **Data:** Smithsonian NMNH Paleobiology fossil data (CC0).
  - Raw: `workspace.default.nmnh_paleo_raw` (nested JSON, about 746k records).
  - Clean tables for Genie: `workspace.default.nmnh_paleo_specimens` (one row per specimen) and
    `workspace.default.nmnh_paleo_images` (one row per image, joined on `record_id`).
    **Check the actual table names** in the Catalog. Some may differ slightly. The scripts don't
    hard-code table names, so this only matters for the README text.
- **Naming:** Databricks renamed "Genie Spaces" to "Genie Agents". The API and SDK still say
  *space* (`get_space`, `serialized_space`, `space_id`). Use SDK names in code and "Genie Agent"
  in prose and comments.

### The two agents (same workspace)

| Agent | Role | Edited how |
|---|---|---|
| `Fossils (dev)` | Sandbox. David experiments in the UI. | Databricks UI |
| `Fossils` | "Production". | **Only** by the deploy script, from the committed file. Never by hand. |

### The workflow these scripts support

1. David improves `Fossils (dev)` in the UI.
2. **Export**: the dev agent's config is saved to `databricks/genie/fossils_space.json`.
3. David reviews the Git diff, then commits and pushes. Git is the source of truth.
4. **Deploy**: the committed file updates the production agent `Fossils`.
5. David runs the benchmarks in the UI on production to confirm.

---

## 2. Facts already verified (don't re-derive; do re-check the SDK version in the notebook)

These were checked against `databricks-sdk==0.142.0` (the version installed on David's Mac,
pinned in `website/backend/requirements.txt`) and against the Databricks docs.

**SDK methods on `WorkspaceClient().genie` (all exist in 0.142.0):**

| Method | Signature (keyword-only args after `*`) |
|---|---|
| `get_space` | `get_space(space_id, *, include_serialized_space=None) -> GenieSpace` |
| `update_space` | `update_space(space_id, *, description=None, etag=None, parent_path=None, serialized_space=None, title=None, warehouse_id=None) -> GenieSpace` |
| `create_space` | `create_space(warehouse_id, serialized_space, *, description=None, parent_path=None, title=None) -> GenieSpace` (**don't use**, see section 7) |
| `list_spaces` | `list_spaces(*, page_size=None, page_token=None)` (does **not** return `serialized_space`) |

**`GenieSpace` fields:** `space_id`, `title`, `description`, `etag`, `parent_path`,
`serialized_space` (a JSON **string**), `warehouse_id`, `create_time`, `update_time`.

**API behavior:**
- `include_serialized_space=True` requires at least **CAN EDIT** on the space.
- `update_space(serialized_space=...)` is a **full replacement** of the config. Arguments left as
  `None` are simply not sent, so they stay unchanged. For example, leaving out `warehouse_id` keeps
  production's current warehouse.
- `etag`: if you pass it, the update fails when the space changed since you read it. If you leave
  it out, the update always applies.
- **`serialized_space` structure (schema `version: 2`)**. Top-level keys: `version`, `config`
  (`sample_questions`), `data_sources` (`tables`, `metric_views`, each with optional
  `column_configs`), `instructions` (`text_instructions`, `example_question_sqls`, `sql_functions`,
  `join_specs`, `sql_snippets`), and **`benchmarks`** (`questions`, each with `id`, `question`,
  `answer`).
- **ID fields** are 32-character lowercase hex strings. **Never generate, change or strip IDs.**
- **The API requires arrays to be pre-sorted** (tables by `identifier`, column configs by
  `column_name`, questions and instructions by `id`). So **only sort dictionary keys
  (`sort_keys=True`) and never reorder lists.** `json.dumps(sort_keys=True)` does exactly this, so
  just don't add any list sorting of your own.

**Benchmarks:** according to the docs, benchmark **questions and answers** are part of
`serialized_space` (`benchmarks.questions`), so they will be version-controlled. Benchmark **run
results** (eval runs) are not part of the config. **Confirm this on the first real export**
(section 9).

---

## 3. Where files go (follow the repo's conventions)

The repo convention (root `README.md`, "Folder layout") says `databricks/` holds **code that runs
on Databricks**. Also, David's Git folder may use **sparse checkout with cone pattern `databricks`**
(see `docs/connecting-repo-to-databricks.md`). In that case, anything outside `databricks/` is
invisible in the workspace. **So put everything under `databricks/genie/`**, not in a root-level
`scripts/` or `genie/` folder.

```
databricks/
  genie/
    genie_common.py        shared helpers: load config, create client, file paths  (new)
    export_genie.py        dev agent  -> fossils_space.json                      (new)
    deploy_genie.py        fossils_space.json -> production agent                (new)
    genie_config.json      space IDs + production title (no secrets)             (new)
    fossils_space.json     the exported config; created by the first export      (generated)
    Genie Sync.ipynb       3-cell runner notebook for use inside Databricks      (new)
```

- Python modules use `snake_case` so they can be imported. The notebook uses the repo's existing
  Title Case With Spaces style (compare `databricks/Turn Uploaded JSON txt into SQL Table.ipynb`).
- Leave `databricks/test.py` and the existing notebook alone.
- **Don't** create `.github/workflows/` files. GitHub Actions are out of scope for now.
  (`.github/workflows/main_function-one.yml` already exists for the Azure app; don't touch it.)

---

## 4. Config file: `databricks/genie/genie_config.json`

```json
{
  "dev_space_id": "PASTE_DEV_SPACE_ID_HERE",
  "prod_space_id": "PASTE_PROD_SPACE_ID_HERE",
  "prod_title": "Fossils",
  "space_file": "fossils_space.json"
}
```

- A space ID is the 32-character hex string in the agent's URL (`.../genie/rooms/<space_id>`).
- **Space IDs are not secrets.** They're useless without authentication, so committing this file is
  fine and keeps the setup plug and play. Add a one-line comment to the README saying this. **No
  tokens, hosts or passwords go anywhere in the repo.**
- `prod_title` exists because the dev agent's title is `Fossils (dev)`. Deploying the dev title
  would rename production. So the **title is never exported**. Deploy always sets production's
  title from this config.
- Every value can be overridden from the command line (section 6), so nothing is hard-coded.
- If the IDs still hold their placeholder values, the scripts must stop with a clear message
  (e.g. "Set dev_space_id in databricks/genie/genie_config.json").

---

## 5. Module design

Keep it flat and simple: three small modules, plain functions, no classes, no frameworks. Use only
the standard library plus `databricks-sdk`. Use type hints and a docstring on every function,
matching `website/backend/integrations/databricks_client/test_connection.py`.

### 5.1 `genie_common.py` (shared helpers, so the two scripts don't repeat code)

| Function | What it does |
|---|---|
| `GENIE_DIR` (constant) | `Path(__file__).resolve().parent`, so all paths work no matter where the script is launched from (Mac terminal or notebook). |
| `load_config() -> dict` | Reads `genie_config.json` from `GENIE_DIR` and returns it as a dict. |
| `get_client(profile: str \| None = None) -> WorkspaceClient` | `WorkspaceClient(profile=profile)` if a profile is given, else `WorkspaceClient()`. In a notebook it authenticates automatically. On the Mac it uses `~/.databrickscfg` from `databricks auth login`. |
| `check_sdk_supports_genie(client) -> None` | Checks for `get_space` and `update_space` on `client.genie` with `hasattr`. If either is missing, raises a clear error: "Your databricks-sdk is too old; run `%pip install --upgrade databricks-sdk` then `dbutils.library.restartPython()` (notebook), or `pip install --upgrade databricks-sdk` (Mac)." Serverless notebooks may ship an older preinstalled SDK, so this check matters. |
| `space_file_path(config: dict) -> Path` | `GENIE_DIR / config["space_file"]`. |
| `require_space_id(value: str, name: str) -> str` | Raises a clear error if the value is empty or still a `PASTE_..._HERE` placeholder. |

### 5.2 `export_genie.py`

**Public function (importable from a notebook):**
`export_space(space_id: str, output_path: Path, client: WorkspaceClient) -> Path`

Steps:
1. `client.genie.get_space(space_id, include_serialized_space=True)`: one API call.
2. If `space.serialized_space` is empty, raise a clear error. The likely cause is missing CAN EDIT
   permission.
3. `json.loads(space.serialized_space)` turns the **string** into a real dict.
4. Build the file contents with **only what's needed to redeploy**:
   ```json
   { "description": "<space.description>", "serialized_space": { ...parsed dict... } }
   ```
   - **Leave out** (volatile or environment-specific, would cause noisy diffs): `space_id`,
     `title` (see section 4), `etag`, `create_time`, `update_time`, `warehouse_id`, `parent_path`.
   - Don't edit anything inside `serialized_space`.
5. Write with `json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)` plus a trailing
   `"\n"`, UTF-8. `indent=2` gives one value per line, so diffs are readable. `sort_keys` gives a
   stable key order, so diffs are clean. `ensure_ascii=False` keeps characters readable instead of
   `é` escapes. The trailing newline keeps Git happy.
6. Print a short summary: the path written and counts of tables, sample questions, example SQLs,
   text instructions and benchmark questions (use `.get(..., [])` so missing sections count as 0).
   Say explicitly when there are 0 benchmark questions or no `benchmarks` key.
7. Print the next step: "Review the diff, then commit and push."

**CLI (`if __name__ == "__main__":` → `main()`, using `argparse`):**
- `--space-id` (default: `dev_space_id` from config)
- `--output` (default: `space_file_path(config)`)
- `--profile` (default: none, meaning default auth)
- On success exit 0. On failure print a clear, human message and `sys.exit(1)`. Catch
  `databricks.sdk.errors.NotFound`, `PermissionDenied`, the general `DatabricksError`, and
  `ValueError` (missing or misconfigured credentials, as in `test_connection.py`). Don't print full
  tracebacks for these expected errors.

### 5.3 `deploy_genie.py`

**Public function:**
`deploy_space(space_id: str, input_path: Path, title: str, client: WorkspaceClient, dry_run: bool = False) -> bool`
(returns `True` if production was changed, `False` if it was already up to date)

Steps:
1. Read and parse the JSON file. Raise a clear error if it's missing ("Run export first") or isn't
   valid JSON.
2. **Validate before sending anything** (cheap, no API calls): `serialized_space` exists,
   `serialized_space["version"] == 2`, and `data_sources` exists. Fail with a clear message
   otherwise.
3. **Only-if-changed check (safe to re-run, saves quota):**
   `client.genie.get_space(space_id, include_serialized_space=True)`. Compare production's parsed
   `serialized_space`, `description` and `title` with the file (compare **dicts**, not strings, so
   whitespace and key order don't matter). If all are equal, print "Production is already up to
   date. Nothing to deploy." and return `False`.
4. If `dry_run`, print which parts would change (config, description, title) and return without
   updating.
5. `client.genie.update_space(space_id, serialized_space=json.dumps(file["serialized_space"]), description=file["description"], title=title)`.
   - Use `json.dumps` with no `indent`. **Don't** re-sort lists (section 2).
   - **Don't** pass `warehouse_id` or `parent_path`. Production keeps its own.
   - **Update only. Never create.** If the ID isn't found, fail with "Production agent not found.
     Check prod_space_id". Never fall back to `create_space`.
6. **Verify:** call `get_space(..., include_serialized_space=True)` again and compare with the
   file. Print `✅ Deployed to production agent "<title>" (<space_id>)` on success, or a clear `❌`
   message if it doesn't match. Mismatches can be legitimate if the server adds or normalizes
   fields, so show which top-level keys differ rather than dumping everything.
7. Print the next step: "Run the benchmarks on the production agent in the UI."

**CLI:** `--space-id` (default `prod_space_id`), `--input` (default `space_file_path(config)`),
`--title` (default `prod_title`), `--profile`, `--dry-run`. Same error handling and exit codes as
export.

Total API cost per deploy: 2 GETs + at most 1 update + 1 GET. Only a small JSON payload is sent.

### 5.4 `Genie Sync.ipynb` (runner inside Databricks)

A short markdown cell explaining the workflow, then three code cells:
1. *(Only if the SDK check fails)* `%pip install --upgrade databricks-sdk` and
   `dbutils.library.restartPython()`, commented out by default with an explanation.
2. **Export:** import from `genie_common` and `export_genie`, then call
   `export_space(...)` with values from `load_config()`.
3. **Deploy:** same, with `deploy_space(..., dry_run=True)`, with a comment telling David to change
   it to `False` to really deploy.

Notes for the notebook:
- In Git folders the notebook's own directory is on `sys.path`, so `import export_genie` works.
  Add a comment that after editing a `.py` file you need `%load_ext autoreload` +
  `%autoreload 2` (or detach and reattach) to pick up changes.
- A file written from the notebook lands in the Git folder as an uncommitted change. David commits
  it from the Git folder UI or on his Mac.

---

## 6. How David runs it

**On the Mac** (from the repo root, in any venv with `databricks-sdk` ≥ the version checked in
section 9; `website/backend/.venv` already has 0.142.0):

```bash
databricks auth login --host https://<workspace-url> --profile fossils   # one time, opens browser
python databricks/genie/export_genie.py --profile fossils                 # dev -> fossils_space.json
git diff databricks/genie/fossils_space.json                              # review
git add databricks/genie/fossils_space.json && git commit -m "Genie: ..." && git push
python databricks/genie/deploy_genie.py --profile fossils --dry-run       # preview
python databricks/genie/deploy_genie.py --profile fossils                 # deploy to production
```

**In Databricks:** open `databricks/genie/Genie Sync.ipynb` and run the export cell, commit and
push via the Git folder, then run the deploy cell. On the Mac, `git pull` afterwards to stay in sync.

---

## 7. Explicitly out of scope

- **"Create production agent if it doesn't exist."** Don't build it. David wants to be asked first.
  **Ask David** whether he wants it. If yes, it should be a separate script
  (`create_prod_genie.py`) that takes `--warehouse-id` and `--parent-path`, calls
  `client.genie.create_space(...)` once, prints the new ID and tells him to paste it into
  `genie_config.json`. The simpler alternative, which I'd recommend for now, is for David to create
  the empty `Fossils` agent once in the UI and copy its ID.
- GitHub Actions / automatic deployment.
- Running benchmarks via the API (`genie_create_eval_run` exists in the SDK). Maybe later; just
  mention it in the README as a possible next step.

---

## 8. Code style (important to David)

- **Comment every line or small group of lines: what it does and why**, short and plain. Match
  the tone of the existing notebook, for example:
  ```python
  # Replace the table if it exists; safe to re-run.
  ```
  Each file starts with a module docstring that says what the script does, when to use it, and
  how to run it (Mac and notebook), like `test_connection.py`.
- Simple, readable, flat. Plain functions, early returns, no classes, no clever one-liners, no
  unnecessary abstraction. The shared module exists only to avoid copy-pasting.
- Descriptive `snake_case` names (`space_file_path`, not `sfp`). Type hints on every function.
- Use `pathlib.Path` for paths and `argparse` for CLI arguments.
- Functions **raise** exceptions. Only `main()` catches them, prints a friendly message and exits
  with code 1. This makes the functions safe to call from a notebook.
- Use `print` for output (no logging setup needed at this size). Use clear ✅ / ❌ markers for the
  final result.
- No secrets, no tokens, no workspace URLs in any file.

### `.gitignore`
- Add `__pycache__/` to the **root** `.gitignore`. Importing the modules creates it, and the
  existing rule only covers `website/`. Keep the file's existing comment style, where each rule
  has a short comment explaining why.
- Nothing else is needed. Credentials live in `~/.databrickscfg` on the Mac, outside the repo.

### README
Add a short section to the root `README.md` (and a line under `databricks/` in "Folder layout"):

> ## Genie Agent (config as code)
> Genie configuration is version-controlled. Changes are developed in a dev agent (`Fossils (dev)`),
> exported to `databricks/genie/fossils_space.json` for review in Git, and deployed to production
> (`Fossils`) from Git. Production is never edited by hand.

Follow it with the run commands from section 6, one sentence saying that space IDs in
`genie_config.json` aren't secrets, and one sentence saying what is and isn't version-controlled
(config and benchmark questions: yes; warehouse, permissions, benchmark run results and
conversations: no).

---

## 9. Verification checklist (do these, then report back)

1. In a serverless notebook, print `databricks.sdk.version.__version__` and confirm that
   `get_space` and `update_space` exist with the signatures in section 2. If they're missing or
   different, say so and recommend upgrading. Don't guess new names.
2. Run export against the dev agent. Confirm the file is written, pretty-printed with sorted keys,
   and contains **no** `space_id`, `title`, `etag`, timestamps or `warehouse_id`.
3. **Benchmarks:** confirm whether the exported `serialized_space` has a `benchmarks.questions`
   list containing the dev agent's benchmark questions. Report clearly either way.
4. Export twice without changing anything in the UI. `git diff` should be **empty**. If not,
   report which fields change between exports. They may need to be dropped as volatile.
5. Run deploy with `--dry-run`, then for real, then run it a **second** time. The second run must
   say "already up to date" and make no update call.
6. Confirm production's title is still `Fossils` (not `Fossils (dev)`) and its warehouse didn't
   change.
7. Confirm that writing the JSON file from a serverless notebook into the Git folder works.

## 10. What to report back to David

- The files created or changed.
- **Anything you couldn't verify**, stated plainly. In particular:
  - the SDK version available in the serverless notebook environment and whether it has the
    Genie methods
  - whether benchmarks are in `serialized_space` (checklist item 3)
  - whether repeated exports are byte-for-byte stable (checklist item 4)
  - whether the post-deploy verification found any server-side normalization differences
  - whether writing workspace files from a serverless notebook worked
- The question from section 7: **does David want the one-time "create production agent" script?**
