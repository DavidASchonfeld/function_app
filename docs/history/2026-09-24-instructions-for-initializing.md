# Instructions for Initializing (my original setup notes)

> **Outdated. Use [../running-and-deploying.md](../running-and-deploying.md) instead.** It has the current
> steps for setting up, running locally, deploying, and creating the Function App on Flex Consumption.
> I'm keeping these notes only as a record of how the project started. Some steps here no longer apply:
> the venv must be Python 3.14, `npm run setup` (in `website/`) now installs the Node packages, and
> `npm start` / `npm run dev` (in `website/`) run the app without activating the venv first.

> **Note:** The app now lives in `website/backend/`. Run every command below from that folder (`cd website/backend` first).

1. Create Virtual Environment
``python -m venv .venv``
2. Activate Virtual Environment
(Every time you open new termainl)
``
source .venv/bin/activate      # Mac
.venv\Scripts\activate         # Windows
``

3. Create boilerplate "Azure Function" project files

 - requirements.txt <- list of Python packages
 - function_app.py
 - host.json  <- Runtime configuration
 - local.settings.json <- Holds local-only settings and secrets. also works as initializing environmental variables. Do not commit it to Git.
 - package.json  <- describes Functions tools version
 - .funcignore <- tells "Azure Function" to not look at the listed files (works like .gitignore)
 
4. To install dependencies:
``
pip install -r requirements.txt
npm install
``

5. Install "Azure Core Tools" to run Azure functions locally.s
``brew tap azure/functions``

6. Run locally
First, activate the virtual environment (Step 2, listed above)
Second, start the app: ``npm start``

By default, it uses port 7071



###
Instructions for Initializing the "Azure Function" in the Azure Website:
1. Push your repo to GitHub.
2. In the Azure Portal, create a Function App:
 - Plan: Flex Consumption
 - Runtime: Python, same version as your local one
 - In the Function App, go to Deployment Center, choose GitHub, and select your repo and branch main.
 - Azure adds a workflow file to your repo. Run git pull to get it locally.
 - Add any secrets under Function App -> Settings -> Environment variables. These are the Azure equivalent of local.settings.json.

 Workflow

activate venv -> edit function_app.py -> npm start -> test -> git commit -> git push
