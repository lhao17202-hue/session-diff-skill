#!/usr/bin/env python3
"""Initialize .session-diff/ directory structure for a project.

Usage:
    python setup.py --project-dir /path/to/project [--project-name "my-app"]

Creates:
    .session-diff/
        sessions/       (audit reports stored by date)
        index.json      (master index of all sessions)
"""

import json
import sys
from datetime import datetime
from pathlib import Path


LOG_DIR = ".session-diff"


def main():
    import argparse
    parser = argparse.ArgumentParser(
        description="Initialize session-diff tracking for a project"
    )
    parser.add_argument("--project-dir", default=".", help="Project root directory")
    parser.add_argument("--project-name", help="Project name (default: directory name)")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    project_name = args.project_name or project_dir.name

    log_dir = project_dir / LOG_DIR
    dirs = [
        log_dir,
        log_dir / "sessions",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f"  OK {d.relative_to(project_dir)}")

    # Create index.json
    index_path = log_dir / "index.json"
    if not index_path.exists():
        index = {
            "project": project_name,
            "created": datetime.now().strftime("%Y-%m-%d"),
            "sessions": [],
            "total_sessions": 0,
            "total_files_changed": 0,
            "tags_summary": {}
        }
        index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  OK index.json created")

    print(f"\nDone. Session audit reports will be saved to: {log_dir}")
    print(f"Run session_diff.py at the end of each AI coding session to capture changes.")


if __name__ == "__main__":
    main()
