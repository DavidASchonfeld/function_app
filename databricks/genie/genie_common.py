"""Shared helpers for the Genie Agent export/deploy scripts.

This module is imported by export_genie.py and deploy_genie.py so they
don't repeat the same setup code.  It is also imported by the "Genie Sync"
notebook inside Databricks.

Run from the Mac terminal:
    python databricks/genie/export_genie.py --profile fossils
    python databricks/genie/deploy_genie.py --profile fossils

Or from the notebook:
    from genie_common import load_config, get_client
"""

from __future__ import annotations

# json: read and write the config file and the serialized-space file.
import json
# Path: build file paths in a cross-platform way.
from pathlib import Path
# typing.Any: the config dict can hold strings and other types.
from typing import Any

# WorkspaceClient: the main entry point for the Databricks SDK.
from databricks.sdk import WorkspaceClient


# The directory this file lives in (databricks/genie/).
# resolve() makes it absolute, so paths work no matter where
# the script is launched from (Mac terminal or notebook).
GENIE_DIR: Path = Path(__file__).resolve().parent


def load_config() -> dict[str, Any]:
    """Read genie_config.json from GENIE_DIR and return it as a dict.

    The config file holds the dev and production space IDs, the
    production title, and the name of the serialized-space file.
    It contains no secrets (space IDs are useless without auth).
    """
    # Build the full path to the config file.
    config_path = GENIE_DIR / "genie_config.json"

    # Open and parse the JSON file (UTF-8 keeps any special characters).
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)


def get_client(profile: str | None = None) -> WorkspaceClient:
    """Create a Databricks WorkspaceClient.

    If a profile name is given, use it (for the Mac, where profiles live
    in ~/.databrickscfg after `databricks auth login`).  If no profile is
    given, the SDK picks up authentication automatically (in a notebook
    it uses the workspace's built-in auth; on the Mac it uses the
    default profile).
    """
    # Profile given -> use that specific auth profile (e.g. "fossils").
    if profile is not None:
        return WorkspaceClient(profile=profile)

    # No profile -> let the SDK figure out auth on its own.
    return WorkspaceClient()


def check_sdk_supports_genie(client: WorkspaceClient) -> None:
    """Verify the installed databricks-sdk has the Genie methods these scripts need.

    Serverless notebooks may ship an older preinstalled SDK that lacks
    genie.get_space or genie.update_space.  If either is missing, raise
    a clear error with the fix.
    """
    # Check for get_space (needed by both export and deploy).
    if not hasattr(client.genie, "get_space"):
        raise RuntimeError(
            "Your databricks-sdk is too old.  Run "
            "`%pip install --upgrade databricks-sdk` then "
            "`dbutils.library.restartPython()` (notebook), or "
            "`pip install --upgrade databricks-sdk` (Mac)."
        )

    # Check for update_space (needed by deploy).
    if not hasattr(client.genie, "update_space"):
        raise RuntimeError(
            "Your databricks-sdk is too old.  Run "
            "`%pip install --upgrade databricks-sdk` then "
            "`dbutils.library.restartPython()` (notebook), or "
            "`pip install --upgrade databricks-sdk` (Mac)."
        )


def space_file_path(config: dict[str, Any]) -> Path:
    """Return the full path to the serialized-space JSON file.

    The file name comes from the config (default: fossils_space.json),
    so you can point both scripts at a different file by editing
    genie_config.json.
    """
    # GENIE_DIR + the file name from config = absolute path.
    return GENIE_DIR / config["space_file"]


def require_space_id(value: str, name: str) -> str:
    """Validate a space ID from the config or command line.

    Raises a clear error if the value is empty or still a placeholder
    (PASTE_..._HERE), so the scripts fail early with a helpful message
    instead of a confusing API error.
    """
    # Empty or whitespace-only -> the config wasn't filled in.
    if not value or not value.strip():
        raise ValueError(f"Set {name} in databricks/genie/genie_config.json")

    # Still the placeholder -> David hasn't pasted the real ID yet.
    if "PASTE_" in value and "HERE" in value:
        raise ValueError(f"Set {name} in databricks/genie/genie_config.json")

    return value
