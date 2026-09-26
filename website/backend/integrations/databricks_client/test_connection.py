"""
Quick check that I can authenticate to a Databricks workspace.

The SDK picks up credentials automatically from environment variables.
Set ONE of the following before running:

  Personal Access Token:
    export DATABRICKS_HOST="https://<your-workspace>.azuredatabricks.net"
    export DATABRICKS_TOKEN="dapi..."

  Service Principal (OAuth machine-to-machine):
    export DATABRICKS_HOST="https://<your-workspace>.azuredatabricks.net"
    export DATABRICKS_CLIENT_ID="<service principal application id>"
    export DATABRICKS_CLIENT_SECRET="<service principal OAuth secret>"

Or put them in local.settings.json - this script loads that file automatically.

Run from the website/backend folder:
    python -m integrations.databricks_client.test_connection
"""

import sys

from databricks.sdk import WorkspaceClient
from databricks.sdk.errors.base import DatabricksError

from core.local_settings import load_local_settings


def check_databricks_connection() -> bool:
    """Log in to Databricks and print who we are logged in as.

    Returns True if the connection worked, False if it did not.
    """
    try:
        client = WorkspaceClient()
        current_user = client.current_user.me()
    except ValueError as error:
        print(f"Databricks credentials are missing or misconfigured: {error}")
        return False
    except DatabricksError as error:
        print(f"Databricks rejected the request (check your token or permissions): {error}")
        return False

    print("Connected to Databricks successfully!")
    print(f"  Workspace: {client.config.host}")
    print(f"  Auth type: {client.config.auth_type}")
    print(f"  User:      {current_user.user_name}")
    return True


if __name__ == "__main__":
    load_local_settings()
    is_connected = check_databricks_connection()
    if not is_connected:
        sys.exit(1)  # A non-zero exit code tells the terminal/CI that the test failed.
