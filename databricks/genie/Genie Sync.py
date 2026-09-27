# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# DBTITLE 1,Workflow
# MAGIC %md
# MAGIC ## Genie Sync — Export and Deploy the Fossils Agent
# MAGIC
# MAGIC This notebook version-controls the Genie Agent configuration:
# MAGIC
# MAGIC 1. **Export** — saves the dev agent's config (`Fossils (dev)`) to `fossils_space.json`.
# MAGIC 2. Review the Git diff, then commit and push.
# MAGIC 3. **Deploy** — updates the production agent (`Fossils`) from the committed file.
# MAGIC
# MAGIC Run the cells top to bottom. Edit `genie_config.json` first to paste in the
# MAGIC real space IDs (they're in the agent URLs: `.../genie/rooms/<space_id>`).
# MAGIC
# MAGIC > **Tip:** after editing a `.py` file, run `%load_ext autoreload` and
# MAGIC > `%autoreload 2` (or detach and reattach the notebook) to pick up changes.

# COMMAND ----------

# DBTITLE 1,SDK upgrade (optional)
# ── Optional: upgrade the SDK if the check below fails ──────────────
# Serverless notebooks may ship an older databricks-sdk that lacks the
# Genie methods (get_space, update_space). If the export or deploy cell
# below raises "Your databricks-sdk is too old", uncomment these two
# lines, run them, then re-run the export/deploy cell.
#
# %pip install --upgrade databricks-sdk
# dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Export
# ── Export: dev agent -> fossils_space.json ──────────────────────────
# Imports work because in Git folders the notebook's own directory
# is on sys.path automatically.
from genie_common import (
    load_config,
    get_client,
    check_sdk_supports_genie,
    space_file_path,
    require_space_id,
)
from export_genie import export_space

# Load the config (space IDs, file name, etc.).
config = load_config()

# Create a client (auto-auth in the notebook) and check the SDK version.
client = get_client()
check_sdk_supports_genie(client)

# Export the dev agent's config to the JSON file.
dev_id = require_space_id(config["dev_space_id"], "dev_space_id")
output = space_file_path(config)
export_space(dev_id, output, client)

# COMMAND ----------

# DBTITLE 1,Deploy
# ── Deploy: fossils_space.json -> production agent ───────────────────
from genie_common import (
    load_config,
    get_client,
    check_sdk_supports_genie,
    space_file_path,
    require_space_id,
)
from deploy_genie import deploy_space

# Load the config (same as above, repeated so each cell is self-contained).
config = load_config()
client = get_client()
check_sdk_supports_genie(client)

# Deploy to production. dry_run=True just previews — change to False
# to actually update the production agent.
prod_id = require_space_id(config["prod_space_id"], "prod_space_id")
input_path = space_file_path(config)
title = config["prod_title"]
deploy_space(prod_id, input_path, title, client, dry_run=True)