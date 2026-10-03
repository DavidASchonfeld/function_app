# Databricks setup: service principal for the Function App

The website backend (`website/backend/`) talks to Databricks as a **service principal**, a non-human
Databricks identity with its own login. The code that uses it is in
`website/backend/integrations/databricks_client/`:

- `test_connection.py` checks that the login works.
- `genie_client.py` asks a Genie Agent a question and returns the answer.
- `ask_genie.py` is a command-line wrapper around `genie_client.py`.

Do these steps once per workspace. Each Genie Agent you want the backend to use also needs the
per-agent permissions in [step 4](#4-grant-the-permissions).

## 1. Create the service principal

1. In Databricks, click your profile icon (top right), then **Settings**.
2. Under **Workspace admin**, open **Identity and access**. Next to **Service principals**, click **Manage**.
3. Click **Add service principal**, then **Add new**, and give it a name (e.g. `function-app`).
4. Open the new service principal. On its **Configurations** tab, turn on:
   - **Workspace access**
   - **Databricks SQL access** (Genie runs its queries on a SQL warehouse)
5. Copy the **Application ID** (a GUID). This is the service principal's client ID.

## 2. Create an OAuth secret

1. Open the service principal, then the **Secrets** tab, then **Generate secret**.
2. Pick a lifetime and click **Generate**.
3. Copy the **Secret** right away, because Databricks only shows it once. If you lose it, generate a new one.

When the secret expires, generate a new one and update the settings in step 3.

## 3. Give the backend the credentials

Add these to `website/backend/local.settings.json` under `"Values"` (never commit this file).
In Azure, add the same names under the Function App's **Settings, Environment variables**.

| Setting | Value |
|---|---|
| `DATABRICKS_HOST` | Workspace URL, e.g. `https://<your-workspace>.cloud.databricks.com` |
| `DATABRICKS_CLIENT_ID` | The Application ID from step 1 |
| `DATABRICKS_CLIENT_SECRET` | The secret from step 2 |

The Databricks SDK reads these names automatically, so the code doesn't need any other configuration.

> **Personal access token instead (local testing only):** set `DATABRICKS_HOST` and `DATABRICKS_TOKEN`
> (create the token under **Settings, Developer, Access tokens**). The backend then acts as *you*,
> so don't use this for the deployed app.

## 4. Grant the permissions

Genie runs each question **as the identity that asks it**. Sharing the agent alone is not enough:
the service principal must also be able to use the warehouse and read every table the agent uses.

| # | Grant on | Permission | Where in the UI | Needed because |
|---|---|---|---|---|
| 1 | The service principal itself | **Workspace access** entitlement | Settings, Identity and access, Service principals, *(SP)*, Configurations | Lets it use the workspace at all |
| 2 | The service principal itself | **Databricks SQL access** entitlement | Same page as #1 | Lets it run SQL on a warehouse |
| 3 | The Genie Agent | **Can Run** | Genie, *(agent)*, **Share** | Lets it find and ask the agent |
| 4 | The agent's SQL warehouse | **Can Use** | SQL Warehouses, *(warehouse)*, **Permissions** | Genie runs its SQL on this warehouse |
| 5 | Each **catalog** the agent's tables are in | **USE CATALOG** | Catalog, *(catalog)*, **Permissions**, **Grant** | Lets it open the catalog |
| 6 | Each **schema** the agent's tables are in | **USE SCHEMA** | Catalog, *(catalog)*, *(schema)*, **Permissions**, **Grant** | Lets it open the schema |
| 7 | Each **table** the agent uses | **SELECT** | Catalog, *(catalog)*, *(schema)*, *(table)*, **Permissions**, **Grant** | Lets it read the rows |

Rows 1–2 are done once. Rows 3–7 are needed for each Genie Agent.
To see which tables an agent uses, open the agent and go to **Configure, Data**.
To see its warehouse, check the warehouse picker at the top of the agent.

**Example (Fossils agent):**

| Grant on | Name | Permission |
|---|---|---|
| Genie Agent | `Fossils` | Can Run |
| SQL warehouse | the warehouse selected in `Fossils` | Can Use |
| Catalog | `workspace` | USE CATALOG |
| Schema | `workspace.default` | USE SCHEMA |
| Table | `workspace.default.nmnh_paleo_structured` | SELECT |

### Quickest way to grant rows 5–7: SQL Editor

Instead of clicking through Catalog Explorer, open **SQL Editor** in the left sidebar, paste the queries
below, replace `<application-id>` with the service principal's Application ID from step 1, and click **Run all**.
This is how the Fossils permissions were granted.

```sql
GRANT USE CATALOG ON CATALOG workspace TO `<application-id>`;
GRANT USE SCHEMA ON SCHEMA workspace.default TO `<application-id>`;
GRANT SELECT ON TABLE workspace.default.nmnh_paleo_structured TO `<application-id>`;
```

- Keep the **backticks** around the Application ID. It contains dashes, and without them the query fails.
- For another agent, change the catalog, schema and table names to match its tables, with one `SELECT` line per table.
- The Application ID isn't a password, but don't commit your real one. Keep the placeholder in the repo.

## 5. Check that it works

From `website/`:

```bash
python -m integrations.databricks_client.test_connection
python -m integrations.databricks_client.ask_genie --agent "Fossils" "How many fossils are there?"
```

| Error | Missing permission |
|---|---|
| `Databricks credentials are missing or misconfigured` | Step 3 settings, or an expired secret |
| `No Genie Agent titled "..." is shared with this identity` | #3 Can Run on the agent |
| `PERMISSION_DENIED ... No access to '<catalog>.<schema>.<table>'` | #5–7 on that table |
| An error mentioning the warehouse or SQL access | #2 or #4 |
