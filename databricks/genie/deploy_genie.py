"""Deploy a Genie Agent configuration from a JSON file to production.

This script reads databricks/genie/fossils_space.json (created by
export_genie.py) and updates the production agent ("Fossils") with that
configuration.  It only updates; it never creates a new agent.

Run from the Mac terminal:
    python databricks/genie/deploy_genie.py --profile fossils --dry-run
    python databricks/genie/deploy_genie.py --profile fossils

Or from the "Genie Sync" notebook inside Databricks:
    from deploy_genie import deploy_space
"""

from __future__ import annotations

# argparse: parse command-line arguments (--space-id, --input, --title, etc.).
import argparse
# json: read the config file and compare serialized_space dicts.
import json
# sys: exit with a non-zero code on failure.
import sys
# Path: build the input file path.
from pathlib import Path

# WorkspaceClient: the Databricks SDK client.
from databricks.sdk import WorkspaceClient
# SDK error types that main() catches to print friendly messages.
from databricks.sdk.errors import (
    DatabricksError,
    NotFound,
    PermissionDenied,
)

# Shared helpers: load config, create client, check SDK, resolve paths.
from genie_common import (
    check_sdk_supports_genie,
    get_client,
    load_config,
    require_space_id,
    space_file_path,
)


def deploy_space(
    space_id: str,
    input_path: Path,
    title: str,
    client: WorkspaceClient,
    dry_run: bool = False,
) -> bool:
    """Deploy a config file to a production Genie Agent.

    Returns True if production was changed, False if it was already up to date.
    Never creates a new agent; only updates an existing one.
    """
    # ── 1. Read and parse the JSON file ──────────────────────────────
    # Fail clearly if the file is missing (David hasn't run export yet).
    if not input_path.exists():
        raise FileNotFoundError(
            f"Config file not found: {input_path}. Run export first."
        )

    # Parse the JSON; fail clearly if it's malformed.
    try:
        file = json.loads(input_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON in {input_path}. Re-run export.")

    # ── 2. Validate the file before any API calls (cheap) ────────────
    # serialized_space must be present (it's the actual config payload).
    if "serialized_space" not in file:
        raise ValueError("Missing 'serialized_space' in the config file.")
    ss = file["serialized_space"]

    # Schema version must be 2 (the only version the API supports).
    if ss.get("version") != 2:
        raise ValueError(
            f"Expected serialized_space version 2, got {ss.get('version')}."
        )

    # data_sources must be present (tables are the core of the agent).
    if "data_sources" not in ss:
        raise ValueError("Missing 'data_sources' in serialized_space.")

    # ── 3. Only-if-changed check (saves API quota) ────────────────────
    # Fetch production's current config to compare with the file.
    prod_space = client.genie.get_space(space_id, include_serialized_space=True)

    # Parse production's serialized_space (also a JSON string).
    if prod_space.serialized_space:
        prod_ss = json.loads(prod_space.serialized_space)
    else:
        prod_ss = {}

    # Compare dicts (not strings) so whitespace and key order don't matter.
    config_match = ss == prod_ss
    description_match = file.get("description") == prod_space.description
    title_match = title == prod_space.title

    if config_match and description_match and title_match:
        # Everything is the same -> nothing to do.
        print("Production is already up to date. Nothing to deploy.")
        return False

    # ── 4. Dry run: show what would change, then stop ─────────────────
    if dry_run:
        # Build a list of what differs, for the preview message.
        changes = []
        if not config_match:
            changes.append("config")
        if not description_match:
            changes.append("description")
        if not title_match:
            changes.append("title")
        print(f"Dry run: would update {', '.join(changes)}.")
        return False

    # ── 5. Update the production agent ────────────────────────────────
    # update_space is a full replacement of serialized_space.
    # Use json.dumps with no indent (the API doesn't need pretty JSON).
    # Don't re-sort lists (the API requires arrays to be pre-sorted).
    # Don't pass warehouse_id or parent_path -> production keeps its own.
    # Don't pass etag -> the update always applies (no optimistic locking).
    client.genie.update_space(
        space_id,
        serialized_space=json.dumps(ss),
        description=file.get("description"),
        title=title,
    )

    # ── 6. Verify the deploy by re-reading and comparing ──────────────
    verify = client.genie.get_space(space_id, include_serialized_space=True)
    verify_ss = (
        json.loads(verify.serialized_space) if verify.serialized_space else {}
    )

    # Compare the file's config with what the server now has.
    if (
        verify_ss == ss
        and verify.description == file.get("description")
        and verify.title == title
    ):
        print(f'✅ Deployed to production agent "{title}" ({space_id})')
    else:
        # Show which top-level keys differ (server may normalize some fields).
        diffs = []
        if verify_ss != ss:
            file_keys = set(ss.keys())
            verify_keys = set(verify_ss.keys())
            changed = file_keys.symmetric_difference(verify_keys)
            if changed:
                diffs.append(f"serialized_space keys differ: {changed}")
            else:
                # Same keys, different values somewhere inside.
                diffs.append(
                    "serialized_space content differs "
                    "(server may have normalized fields)"
                )
        if verify.description != file.get("description"):
            diffs.append("description differs")
        if verify.title != title:
            diffs.append("title differs")
        print(f"❌ Verification mismatch: {'; '.join(diffs)}")

    # ── 7. Tell David the next step ──────────────────────────────────
    print("\nNext: run the benchmarks on the production agent in the UI.")
    return True


def main() -> None:
    """Command-line entry point.  Parses args, catches errors, exits with a code."""
    # Load config for default values (prod_space_id, prod_title, etc.).
    config = load_config()

    # Set up argparse with the five options from the spec.
    parser = argparse.ArgumentParser(
        description="Deploy a Genie Agent config from a JSON file to production."
    )
    parser.add_argument(
        "--space-id",
        default=config.get("prod_space_id", ""),
        help="Production space ID (default: prod_space_id from config).",
    )
    parser.add_argument(
        "--input",
        default=None,
        help="Input file path (default: space_file from config).",
    )
    parser.add_argument(
        "--title",
        default=config.get("prod_title", "Fossils"),
        help="Production agent title (default: prod_title from config).",
    )
    parser.add_argument(
        "--profile",
        default=None,
        help="Databricks auth profile (default: auto).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without updating the agent.",
    )
    args = parser.parse_args()

    # Resolve the input path: CLI arg or config default.
    input_path = Path(args.input) if args.input else space_file_path(config)

    # Validate the space ID (stops with a clear message if still a placeholder).
    space_id = require_space_id(args.space_id, "prod_space_id")

    # Create the client and check the SDK version.
    client = get_client(args.profile)
    check_sdk_supports_genie(client)

    # Run the deploy; catch expected errors and print friendly messages.
    try:
        deploy_space(space_id, input_path, args.title, client, dry_run=args.dry_run)
    except NotFound:
        # The production agent doesn't exist. Never fall back to create_space.
        print(f"❌ Production agent not found. Check prod_space_id: {space_id}")
        sys.exit(1)
    except PermissionDenied:
        # The user lacks permission on the production agent.
        print("❌ Permission denied. Make sure you have CAN EDIT on the agent.")
        sys.exit(1)
    except DatabricksError as e:
        # Any other Databricks API error.
        print(f"❌ Databricks error: {e}")
        sys.exit(1)
    except ValueError as e:
        # Missing or misconfigured credentials, or invalid config file.
        print(f"❌ {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        # The fossils_space.json file is missing.
        print(f"❌ {e}")
        sys.exit(1)


# Run main() only when called from the command line, not when imported.
if __name__ == "__main__":
    main()
