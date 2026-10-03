"""Export a Genie Agent's configuration to a JSON file for version control.

This script reads the "serialized space" from a Genie Agent (usually the
dev agent "Fossils (dev)") and writes it to databricks/genie/fossils_space.json.
The file can then be reviewed in Git, committed, and used by deploy_genie.py
to update the production agent.

Run from the Mac terminal:
    python databricks/genie/export_genie.py --profile fossils

Or from the "Genie Sync" notebook inside Databricks:
    from export_genie import export_space
"""

from __future__ import annotations

# argparse: parse command-line arguments (--space-id, --output, --profile).
import argparse
# json: parse the serialized_space string and write the output file.
import json
# sys: exit with a non-zero code on failure.
import sys
# Path: build the output file path.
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


def export_space(space_id: str, output_path: Path, client: WorkspaceClient) -> Path:
    """Export a Genie Agent's config to a JSON file.

    Makes one API call (get_space with include_serialized_space=True),
    extracts the config, and writes a clean, diff-friendly JSON file.
    Returns the path that was written.
    """
    # One API call: fetch the agent's full configuration.
    # include_serialized_space=True requires CAN EDIT on the space.
    space = client.genie.get_space(space_id, include_serialized_space=True)

    # If serialized_space is empty, this identity probably lacks CAN EDIT permission.
    if not space.serialized_space:
        raise PermissionError(
            "No serialized_space returned. Make sure you have CAN EDIT "
            "permission on the agent."
        )

    # serialized_space is a JSON string; parse it into a real dict.
    parsed = json.loads(space.serialized_space)

    # Build the file contents with only what's needed to redeploy.
    # Leave out volatile / environment-specific fields to keep diffs clean:
    #   space_id, title, etag, create_time, update_time, warehouse_id,
    #   parent_path.
    data = {
        "description": space.description,
        "serialized_space": parsed,
    }

    # Write pretty-printed JSON for readable, stable Git diffs:
    #   indent=2        -> one value per line.
    #   sort_keys=True  -> stable key order (but never reorders lists).
    #   ensure_ascii=False -> keep characters readable (e instead of \u00e9).
    # Trailing newline keeps Git happy.
    text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    output_path.write_text(text, encoding="utf-8")

    # ── Print a short summary of what was exported ──────────────────
    # ss = shorter alias for the parsed serialized_space dict.
    ss = parsed

    # Count tables, sample questions, example SQLs, and text instructions.
    # .get(..., []) so missing sections count as 0.
    tables = ss.get("data_sources", {}).get("tables", [])
    sample_questions = ss.get("config", {}).get("sample_questions", [])
    instructions = ss.get("instructions", {})
    text_instructions = instructions.get("text_instructions", [])
    example_sqls = instructions.get("example_question_sqls", [])
    benchmarks = ss.get("benchmarks", {})
    benchmark_questions = benchmarks.get("questions", [])

    print(f"✅ Exported to {output_path}")
    print(f"   Tables:            {len(tables)}")
    print(f"   Sample questions:  {len(sample_questions)}")
    print(f"   Example SQLs:      {len(example_sqls)}")
    print(f"   Text instructions: {len(text_instructions)}")

    # Report benchmark count; call out zero or missing explicitly.
    if "benchmarks" not in ss:
        print("   Benchmarks:        no benchmarks key in serialized_space")
    else:
        print(f"   Benchmarks:        {len(benchmark_questions)} question(s)")

    # Tell David the next step in the workflow.
    print("\nNext: review the diff, then commit and push.")
    print(f"  git diff {output_path}")

    return output_path


def main() -> None:
    """Command-line entry point.  Parses args, catches errors, exits with a code."""
    # Load config for default values (dev_space_id, space_file, etc.).
    config = load_config()

    # Set up argparse with the three options from the spec.
    parser = argparse.ArgumentParser(
        description="Export a Genie Agent's config to a JSON file for Git."
    )
    parser.add_argument(
        "--space-id",
        default=config.get("dev_space_id", ""),
        help="Space ID to export (default: dev_space_id from config).",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output file path (default: space_file from config).",
    )
    parser.add_argument(
        "--profile",
        default=None,
        help="Databricks auth profile (default: auto).",
    )
    args = parser.parse_args()

    # Resolve the output path: CLI arg or config default.
    output = Path(args.output) if args.output else space_file_path(config)

    # Validate the space ID (stops with a clear message if still a placeholder).
    space_id = require_space_id(args.space_id, "dev_space_id")

    # Create the client and check the SDK version.
    client = get_client(args.profile)
    check_sdk_supports_genie(client)

    # Run the export; catch expected errors and print friendly messages.
    try:
        export_space(space_id, output, client)
    except NotFound:
        # The space ID doesn't match any agent.
        print(f"❌ Agent not found. Check dev_space_id: {space_id}")
        sys.exit(1)
    except PermissionDenied:
        # The user lacks permission on the agent.
        print("❌ Permission denied. Make sure you have CAN EDIT on the agent.")
        sys.exit(1)
    except DatabricksError as e:
        # Any other Databricks API error.
        print(f"❌ Databricks error: {e}")
        sys.exit(1)
    except ValueError as e:
        # Missing or misconfigured credentials (as in test_connection.py).
        print(f"❌ {e}")
        sys.exit(1)


# Run main() only when called from the command line, not when imported.
if __name__ == "__main__":
    main()
