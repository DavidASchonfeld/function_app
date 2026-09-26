"""Load local.settings.json when running Python files WITHOUT the Azure Functions host.

`func start` (and Azure itself) already turns the "Values" in local.settings.json
into environment variables. A plain `python -m ...` run does not, so call
load_local_settings() at the start of any standalone script that needs them.

Do NOT call this from the Function App code itself - the host already handles it.
"""

import json
import os
from pathlib import Path

LOCAL_SETTINGS_FILE = Path(__file__).parent.parent / "local.settings.json"


def load_local_settings() -> None:
    """Copy the "Values" from local.settings.json into environment variables.

    Variables that are already set in the terminal win.
    """
    if not LOCAL_SETTINGS_FILE.exists():
        return

    settings = json.loads(LOCAL_SETTINGS_FILE.read_text())
    for name, value in settings.get("Values", {}).items():
        os.environ.setdefault(name, value)
