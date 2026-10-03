# Running and deploying the website

This page covers three things:

1. [Run it on your computer](#1-run-it-on-your-computer)
2. [How pushing to GitHub deploys it to Azure](#2-how-pushing-to-github-deploys-it-to-azure)
3. [Set up the Function App in Azure (Flex Consumption)](#3-set-up-the-function-app-in-azure-flex-consumption), which you only do once

The app is one **Azure Function App** (named `function-one`). It serves both the website and its API.

---

## 1. Run it on your computer

### One-time setup

You need **Python 3.14**, **Node.js LTS** and VS Code. Then, in a terminal in the `website/` folder.
**A new VS Code terminal already opens there** (it's the folder VS Code has open; the prompt ends in
`website %`). From the repository's top folder (`function_app/`), type `cd website` first.

```bash
# 1. The Python environment (in website/backend/)
cd backend
python3.14 -m venv .venv            # Windows: py -3.14 -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. All the Node packages: Azure Functions tools, the website, the type checker (from website/)
cd ..                               # go up from website/backend/ to website/
npm run setup                       # also works from website/backend/
```

3. Create `website/backend/local.settings.json`. It holds the settings and passwords the app needs on
   your computer. It's never committed.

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

   Where the Databricks values come from: [databricks-service-principal-setup.md](databricks-service-principal-setup.md).
   Without them the website still runs, but every question fails with a message saying so.

Run `npm run setup` again whenever a `package.json` changes (for example after pulling someone's changes).

### Every time

From the `website/` folder (or `website/backend/`: the commands work the same from both).
You don't need to activate the venv; the commands do that themselves.

| Command | Use it when | Then open |
|---|---|---|
| `npm run dev` | You're working on the website. The page reloads every time you save. | http://localhost:5173 |
| `npm start` | You want to try the real setup before pushing: the website is built, and the Function App serves it **exactly like Azure does**. | http://localhost:7071 |

Press **Ctrl+C** to stop. Both commands stop everything they started.

These commands are defined in `website/package.json`, and both run `website/scripts/run.js`, which does
the actual work (builds, starts the servers, stops them together). You never need to run that file yourself.

Wait for the Function App to list its functions (the last one is `website_and_api: http://localhost:7071//{*route}`)
before opening the page.
Answers from Genie can take up to a minute.

If the Function App isn't running (or failed to start), the website shows a saved **sample conversation**
with a notice at the top, instead of an error. If you see that notice unexpectedly, look at the terminal
for the Function App's error.

### Messages you can ignore

| You see | Why it's fine |
|---|---|
| `Process reporting unhealthy ... "azure.functions.webjobs.storage": "Unhealthy"` every 30 seconds | The Function App can't reach its storage account. `npm start` / `npm run dev` prevent this by starting Azurite, a local stand-in (README, "Azurite"), so you'll only see it when the Function App is started some other way (F5 in VS Code, or `npm run functions`). Harmless: only timers, queues and other non-web triggers need storage, and this app only answers web requests. |
| `Skipping 'AzureWebJobsStorage' from local settings as it's already defined` | Expected when `AzureWebJobsStorage` is empty in `local.settings.json`: `npm start` points the Function App at Azurite instead, without changing your file. |
| A long `Traceback ... KeyboardInterrupt ... CancelledError` after Ctrl+C | The Python worker being interrupted while it shuts down. It's printed by Microsoft's worker code, not this app, and nothing is wrong. |
| `npm run setup` reports `7 vulnerabilities (4 moderate, 3 high)` | They're in packages used by Azure Functions Core Tools and Azurite, tools that only run on your computer and are never deployed. **Never run `npm audit fix --force`**: it downgrades Core Tools to version 3, which breaks the app. |

### If you see `{"detail":"Not Found"}` or "The website hasn't been built yet"

Only the Function App was started, without building the website (for example with F5 in VS Code, or
`npm run functions`). Stop it with Ctrl+C and run `npm start` instead.

### How the website gets built and served (you don't have to do anything extra)

The browser can't read `.vue` files. They have to be **built** (compiled) into plain HTML, CSS and
JavaScript first. [vue-basics.md](vue-basics.md) explains what that means. This is already wired in:

| Situation | What builds the website | Where the built files go | Who shows them |
|---|---|---|---|
| `npm run dev` | Vite builds each file on the fly, in memory, as the browser asks for it | Nowhere (nothing is saved) | Vite's dev server, http://localhost:5173 |
| `npm start` | `npm run build` (Vite), automatically, every time you run it | `website/backend/static/` | FastAPI in the Function App, http://localhost:7071 |
| Push to `main` | The deploy workflow runs `npm run build` (Vite) on GitHub's computers | `website/backend/static/`, then into the upload | FastAPI in Azure |

FastAPI shows whatever is in `website/backend/static/` (see `STATIC_DIR` in `website/backend/api/main.py`).
That folder is never committed: it's rebuilt every time, so it can't go stale in Git.

One thing to watch: **pressing F5 in VS Code only starts the Function App; it doesn't build.**
http://localhost:7071 then shows the website from your last `npm start` or `npm run build`, which may be
older than your code. Run `npm run build` in `website/` first, or use `npm start` instead.

### Before you push

```bash
npm run check    # Python type check: must say "0 errors"
npm start        # open http://localhost:7071 and ask the Fossils agent a question
```

---

## 2. How pushing to GitHub deploys it to Azure

### The short version

When you push to the `main` branch on GitHub, **GitHub** builds the app and uploads it to Azure.
Azure doesn't watch the repository itself; GitHub sends the app to Azure.

```
You: git push (to main)
        |
        v
GitHub notices the push, and checks .github/workflows/main_function-one.yml:
"did anything in website/ or .github/workflows/ change?"   no -> nothing happens
        | yes
        v
GitHub Actions (GitHub's build computers) runs the workflow:
   Job 1 "build":
     1. Download the repository
     2. Install Python 3.14 and the packages in requirements.txt (only to catch mistakes early)
     3. Install Node.js and build the website (Vite) into website/backend/static/
     4. Zip up website/backend/  (the Python code + the built website)
   Job 2 "deploy":
     5. Log in to Azure with the publish profile (a password saved as a GitHub secret)
     6. Upload the zip to the Function App "function-one"
        |
        v
Azure installs the Python packages from requirements.txt ("remote build"),
then restarts the Function App with the new code. Takes a few minutes in total.
```

### The pieces involved

| Piece | Where it is | What it does |
|---|---|---|
| **The workflow file** | `.github/workflows/main_function-one.yml` | The step-by-step recipe above. GitHub only looks for recipes in `.github/workflows/`. Azure created the first version (see part 3); it was then changed to fit this repo. Every change has a comment in the file. |
| **GitHub Actions** | The **Actions** tab on the repository's GitHub page | GitHub's service that runs the recipe on its own computers, and shows each run's progress and errors. |
| **The publish profile** | GitHub repository, **Settings → Secrets and variables → Actions**, secret `AZUREAPPSERVICE_PUBLISHPROFILE_...` | The username and password GitHub uses to upload to Azure. Created by Azure when the repo was connected. |
| **The Function App** | Azure Portal, `function-one` | Runs the uploaded code. Its passwords (Databricks) are in its **Environment variables**, not in the code. |

### What is and isn't deployed

- **Deployed:** everything in `website/backend/`, including the website built into `backend/static/`.
- **Not deployed:** `databricks/`, `docs/`, the README, `website/frontend/` source files (only their build is),
  and `local.settings.json` (it's gitignored). Settings for Azure are set in the portal instead (part 3, step 5).
- Pushes that only change `databricks/`, `docs/` or other files outside `website/` don't start a deploy.

### Watching a deploy

1. On the repository's GitHub page, click the **Actions** tab.
2. Click the newest run. Both jobs (**build** and **deploy**) should get a green check mark.
3. A red X means it failed: click the failed job, then the failed step, to see the error.

To deploy without pushing anything (for example, to retry): **Actions → Build and deploy Python project to
Azure Function App - function-one → Run workflow**.

When it's green, open the website (part 3, step 6). If a deploy fails, the problems already solved once
are written up in [history/2026-09-26-deploy-401-unauthorized.md](history/2026-09-26-deploy-401-unauthorized.md).

---

## 3. Set up the Function App in Azure (Flex Consumption)

`function-one` already exists. Follow this only to create it again (for example, in a new Azure account).
The Azure Portal changes its labels now and then; if a name below doesn't match exactly, look for the
closest one.

### Step 1: Create the Function App

1. Open the [Azure Portal](https://portal.azure.com) and choose **Create a resource → Function App**.
2. Hosting plan: choose **Flex Consumption**. It's the current serverless plan: you pay only while it runs,
   and it scales down to nothing when idle.
3. **Basics** tab:
   - **Resource group:** create one (for example `function-one-rg`). It's a folder for everything this app uses.
   - **Function App name:** for example `function-one`. It becomes part of the web address.
   - **Region:** one near you.
   - **Runtime stack:** Python. **Version:** 3.14. It must match `website/backend/.python-version` and
     `PYTHON_VERSION` in the workflow file. If 3.14 isn't offered, pick the newest one and change those two
     files to match.
   - **Instance size:** leave the default.
4. **Storage** tab: let it create a new storage account (the Function App needs one for its own use).
5. **Monitoring** tab: turn **Application Insights** on. It keeps the app's logs, which you'll want when
   something goes wrong.
6. **Deployment** tab: leave continuous deployment off for now (it's set up in step 3, which gives more control).
   If there's a **Basic authentication** option, turn it **on** (the publish profile in step 3 needs it).
7. **Review + create → Create.** Wait for it to finish, then click **Go to resource**.

### Step 2: Allow publish-profile uploads

GitHub logs in with a publish profile, which only works when "basic authentication" is on.

1. In the Function App: **Settings → Configuration → General settings**.
2. Set **SCM Basic Auth Publishing Credentials** to **On**, then **Save**.

Do this **before** step 3. A publish profile created while it was off doesn't work
(that was the cause of the 401 error in the history doc).

### Step 3: Connect the GitHub repository

1. In the Function App: **Deployment → Deployment Center**.
2. **Source:** GitHub. Sign in to GitHub if asked, then pick the organization/account, the repository
   `function_app`, and the branch `main`.
3. **Authentication type:** Basic authentication (this is the publish profile).
4. **Save.** Azure then does two things in GitHub for you:
   - saves the publish profile as a repository secret named `AZUREAPPSERVICE_PUBLISHPROFILE_<random ID>`, and
   - commits a new workflow file to `.github/workflows/`.
5. On your computer, run `git pull` to get that commit.

### Step 4: Replace Azure's workflow file with this repo's

Azure's generated workflow is a general template. It doesn't work for this repo as-is: it doesn't know the
app is in `website/backend/`, doesn't build the website, and uploads the old way that Flex Consumption
apps don't accept (the 404 error in the history doc).

1. Look in the new workflow file for the line `publish-profile: ${{ secrets.AZUREAPPSERVICE_PUBLISHPROFILE_... }}`
   and note the secret's name.
2. Replace the whole file with this repo's version (`main_function-one.yml`, from Git history if it was overwritten).
3. In it, set `publish-profile:` to the secret name from step 1, and `app-name:` to your Function App's name.
4. Commit and push. That starts the first deploy.

What this repo's version changes, compared to Azure's template (each is commented in the file):

| Change | Why |
|---|---|
| `working-directory: website/backend` | The app isn't at the top of the repository. |
| `paths: website/**, .github/workflows/**` | Only deploy when the app changed. |
| Node.js + "Build the website" steps | Builds the website into `backend/static/` so it's in the upload. |
| `zip ... -x "venv/*"` | Leaves the build's leftover venv out of the upload. |
| `sku: 'flexconsumption'` | Uploads the way Flex Consumption apps require. |
| `remote-build: true` | Azure installs the Python packages itself after the upload. |
| No `slot-name` | Flex Consumption apps don't have deployment slots. |

### Step 5: Add the settings the app needs

`local.settings.json` isn't uploaded, so give Azure the same values:

1. In the Function App: **Settings → Environment variables → App settings → Add**.
2. Add `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET`, with the same values as in
   your `local.settings.json`.
3. **Apply**, then confirm. The app restarts with them.

Don't add `FUNCTIONS_WORKER_RUNTIME` here: on Flex Consumption the runtime (Python) is chosen when the app
is created, and the portal refuses that setting.

### Step 6: Open the website

1. Wait for the deploy to finish (part 2, "Watching a deploy").
2. Check that the app's function is listed: Function App → **Overview → Functions**. You should see
   `website_and_api`, `public_website_files` and `public_favicon`. If the list is empty, the upload didn't
   contain the app: check the **build** job's log.
3. Get the access key: Function App → **Functions → App keys**, then under **Host keys** click
   **Show value** next to **default** and copy it.
   The app requires a key on every request (`AuthLevel.FUNCTION` in `website/backend/function_app.py`).
4. URL-encode the key. Keys can contain `+`, `/` and `=`, which mean something special in a web address
   (a `+` is read as a space), so an unencoded key can be rejected even when copied correctly. In a terminal:

   ```bash
   python3 -c "import urllib.parse, getpass; print(urllib.parse.quote(getpass.getpass('Paste the key, then press Enter: '), safe=''))"
   ```

   Paste the key when asked (it stays hidden while you paste); the encoded key is printed.
   Never save the key in a file in this repo.
5. Open `https://<your app's address>/?code=<the encoded key>`. The address is the **Default domain** on the
   **Overview** page: for `function-one` it's `function-one-b8efbyffc8hwcadx.eastus2-01.azurewebsites.net`.
   The website passes the key on to its own API requests. The website's own files (`/assets/...`,
   `/favicon.svg`) don't need the key: browsers can't send it for them, so `website/backend/public_files.py`
   serves them without one. The page itself and the API still need it.

Test the API alone: `https://<address>/api/agents?code=<encoded key>` should list the Fossils agent.

### If something doesn't work

- **The page says "This is a sample conversation":** the website couldn't reach its API. Usually the
  `?code=` key is missing or wrong.
- **Questions fail with a Databricks error:** check the step 5 settings, and the service principal's
  permissions ([databricks-service-principal-setup.md](databricks-service-principal-setup.md)).
- **Anything else:** Function App → **Monitoring → Log stream**, then load the page again. The real error
  appears there.
