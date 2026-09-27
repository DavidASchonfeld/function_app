# Deploy to Azure fails with "Unauthorized (401)"

## The problem
Every push to `main` starts the GitHub Actions workflow (`.github/workflows/main_function-one.yml`), and every run so far has failed.

The workflow has two jobs:

| Job | What it does | Result |
|---|---|---|
| **build** | Installs the Python packages and zips up `website/backend/` | Works |
| **deploy** | Logs in to Azure and uploads the zip to the Function App | Fails |

### Where to see the error
The error is in the run's log on GitHub.com:

1. Go to this repository's page on GitHub.com.
2. Click the **Actions** tab near the top of the page (next to **Code**, **Issues**, **Pull requests**).
3. Click the failed run at the top of the list. Failed runs have a red X.
4. On the left, click the **deploy** job.
5. Expand the **Deploy to Azure Functions** step. The error is at the bottom of it.

The error says:

```
Failed to fetch Kudu App Settings.
Unauthorized (CODE: 401)
Deployment Failed!
```

**What "Kudu" is:** Kudu is the part of Azure that handles deploying code. Whenever an app is created, Azure also creates a companion site for it called **Kudu**. Its address is the app's address with `.scm` added, for example `https://function-one.scm.azurewebsites.net`. Kudu can show the app's settings and accepts ZIP uploads of code.

Source: [Kudu service overview (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/app-service/resources-kudu). That page is written for Azure App Service, which is the system Azure Functions runs on.

**What went wrong with Kudu:** the run's log shows that GitHub's first step when deploying is to ask Kudu for the app's settings (at `https://<scmsite>/api/settings`). Kudu refused, so the deploy stopped right there.

## What the error means
**401 Unauthorized = Azure didn't accept the password.**

To upload the app, GitHub has to log in to Azure. It uses a **publish profile** for that. A publish profile is a small file from Azure that has a username and password in it. The publish profile is saved in GitHub as a secret named:

```
AZUREAPPSERVICE_PUBLISHPROFILE_439E9A73B02C49159E32736E7B0C6149
```

GitHub sent that username and password, and Azure said "no." So the code is fine. **The login is the problem.**

It is not caused by any single commit. It has failed the same way since the very first push.

## Already checked
- **SCM Basic Auth Publishing Credentials** is **On**. (Publish profiles only work when this is on.) So that isn't the cause.

## Most likely cause
**The publish profile saved in GitHub is old or wrong.** This happens when:
- The profile was downloaded **before** SCM Basic Auth was turned on. Profiles downloaded while it was off don't have a working password.
- The profile was reset in Azure after it was saved in GitHub, so the saved password no longer matches.
- Only part of the file was pasted into the secret.

## The fix: put a fresh publish profile into GitHub

### Step 1: Download a new publish profile from Azure
1. Open the [Azure Portal](https://portal.azure.com).
2. Go to the Function App **function-one**.
3. On the **Overview** page, click **Download publish profile** at the top.
   - This saves a file ending in `.PublishSettings`.
   - If the button is greyed out, basic auth isn't really on yet. Check that the setting was **saved**, not just switched on.

### Step 2: Paste it into the GitHub secret
1. Open the file you just downloaded in any text editor (VS Code works).
2. Select **everything** (`Cmd + A`) and copy it (`Cmd + C`).
3. Go to this repository's page on GitHub.com. Click the **Settings** tab near the top of the page, then in the left menu click **Secrets and variables → Actions**.
4. Find `AZUREAPPSERVICE_PUBLISHPROFILE_439E9A73B02C49159E32736E7B0C6149` and click the **pencil** (edit) icon.
5. Delete what's there, paste in the new contents, and click **Update secret**.
6. Delete the `.PublishSettings` file from your computer. It has a password in it, so don't keep it lying around or commit it.

### Step 3: Run the deploy again
Either:
- Go to this repository's page on GitHub.com and click the **Actions** tab near the top of the page. Click the failed run, then click **Re-run failed jobs** in the top right.

or, in the terminal:
```bash
gh run rerun 36278568554 --failed
```

### Step 4: Check that it worked
- On this repository's page on GitHub.com, click the **Actions** tab. In the newest run, both jobs (**build** and **deploy**) should have a green check mark.
- In the Azure Portal, **function-one → Deployment Center → Logs** should show a new deployment.

## If it still says 401
Check these, one at a time:

1. **Is the secret name exactly right?** The name in GitHub must match the name in the workflow file letter for letter.
2. **Is the plan "Flex Consumption"?** Look at **function-one → Overview → Plan type**. Flex Consumption apps deploy differently, and the workflow may need changes to work with them.
3. **Skip the password completely.** Instead of a publish profile, GitHub can log in to Azure with an Azure account set up only for deploying (a "service principal"). It takes more setup but doesn't use basic auth at all. Search for **"azure/login GitHub Actions OpenID Connect"** for the steps.

## Two other things to fix (not the cause of the 401)

### 1. Python version
The workflow uses **Python 3.14** (`PYTHON_VERSION: '3.14'`).
The Function App in Azure has to be set to the **same** version. Check it in **function-one → Settings → Configuration → General settings → Python version**. If Azure doesn't have 3.14, change the workflow (and `website/backend/.python-version`) to the version Azure uses. If they don't match, the app may not start even after the deploy works.

### 2. The `venv` folder was being uploaded by mistake
The zip step copied **everything** in `website/backend/`, including the `venv` folder. That made the upload bigger for no reason. (The `!venv/` line in the upload step didn't help because the zip already had `venv` inside it.)

**Fixed.** The zip step now leaves `venv` out:
```yaml
      - name: Zip artifact for deployment
        run: zip -r release.zip . -x "venv/*"
```

---

# Part 2: After fixing the login, it failed with "Not Found (404)"

## What happened
After the new publish profile was saved, the login worked. The log now said:

```
Successfully acquired app settings from function app (with SCM credential)!
```

But the deploy still failed a little later, in the same **Deploy to Azure Functions** step (see "Where to see the error" above):

```
Setting SCM_DO_BUILD_DURING_DEPLOYMENT in Kudu container to false
Response with status code 405
...
Failed to deploy web package to App Service.
Not Found (CODE: 404)
Deployment Failed!
```

## What it means
- **405** = "you're not allowed to do that here." GitHub tried to change settings through Kudu, and Kudu refused.
- **404** = "that address doesn't exist." GitHub tried to upload the zip to Kudu's upload address (`/api/zipdeploy`), and there was nothing there.

## Why
**function-one runs on the "Flex Consumption" plan.**

Azure has several plans (ways of paying for and running a Function App). Flex Consumption is the newest one. It accepts code uploads a **different, newer way** than the older plans do. The old upload address (`/api/zipdeploy`) doesn't exist on Flex apps, and neither does the old way of changing settings.

The workflow Azure generated didn't tell GitHub that this is a Flex app, so GitHub used the old way, and Azure answered "not found."

## Why Azure generated a workflow that doesn't work
The workflow file comes from a general template Azure has used for years, from before Flex Consumption existed. That template assumes the older plans. When the Deployment Center creates the file, it fills in the app name and the secret, but it doesn't change the deploy step for Flex apps. The result looks correct but uses an upload method Flex apps don't have.

The same template has another problem that affects **every** plan, not just Flex (see "A hidden problem in the build job" below).

## The fix
Two lines were added to the **Deploy to Azure Functions** step in `.github/workflows/main_function-one.yml`, and one line was removed:

```yaml
      - name: 'Deploy to Azure Functions'
        uses: Azure/functions-action@v1
        id: deploy-to-function
        with:
          app-name: 'function-one'
          package: ${{ env.AZURE_FUNCTIONAPP_PACKAGE_PATH }}
          publish-profile: ${{ secrets.AZUREAPPSERVICE_PUBLISHPROFILE_439E9A73B02C49159E32736E7B0C6149 }}
          sku: 'flexconsumption'
          remote-build: true
```

| Change | Why |
|---|---|
| Added `sku: 'flexconsumption'` | Tells GitHub this is a Flex app, so it uploads the new way. |
| Added `remote-build: true` | Tells Azure to install the packages from `requirements.txt` itself, after the upload. |
| Removed `slot-name: 'Production'` | Flex apps don't have "deployment slots," so this setting doesn't apply. |

## A hidden problem in the build job
The build job has these two steps:

```yaml
      - name: Create and start virtual environment
        run: |
          python -m venv venv
          source venv/bin/activate

      - name: Install dependencies
        run: pip install -r requirements.txt
```

It looks like the second step installs the packages into the venv. **It doesn't.** Each step runs in a brand new terminal, so the venv is only "on" during the first step. The second step installs the packages into the build machine's normal Python, and they never end up in the zip.

So even if the upload had worked, the app would have started with none of its packages (FastAPI, etc.) and crashed with an error like `No module named 'fastapi'`.

`remote-build: true` fixes this too. Azure installs the packages itself from `requirements.txt`, so it doesn't matter that they aren't in the zip. The install step in the build job is still useful: if `requirements.txt` has a mistake, the build fails there before anything is uploaded.

## Next step
Commit and push the workflow change. The push starts a new run by itself (the workflow runs whenever something in `.github/workflows/` changes). Check it the same way as before: both jobs should have a green check mark.

## If it fails again
- **Python version:** Flex Consumption only supports certain Python versions. If the new error mentions the Python version or the "runtime," check **function-one → Settings → Configuration** in the Azure Portal, and make sure it matches `PYTHON_VERSION` in the workflow and `website/backend/.python-version`.
- **The app deploys but the website shows an error:** in the Azure Portal, open **function-one → Monitoring → Log stream** and load the site again. The real error shows up there.
