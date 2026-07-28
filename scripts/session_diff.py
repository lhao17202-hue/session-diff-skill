#!/usr/bin/env python3
"""Generate a structured session audit report combining git diff + AI context.

Usage:
    python session_diff.py --project-dir /path/to/project \
        --summary "Implemented JWT auth and fixed navbar" \
        --tasks "Create login API|Configure JWT middleware|Fix navbar CSS" \
        --decisions "Use JWT over Session=stateless scales better" \
        --errors "JWT secret missing=config:added to .env" \
        --pending "Frontend login page=waiting on design mockup" \
        --tags "auth,backend,bugfix"

The script captures git diff automatically and merges it with the
human/AI-provided context to produce a complete session audit report.
"""

import json
import subprocess
import sys
import argparse
from datetime import datetime
from pathlib import Path


LOG_DIR = ".session-diff"
# Files/directories to exclude from reports (self-referential)
EXCLUDE_PREFIXES = (".session-diff/", ".devlog/", ".git/")


# --- Git helpers ---

def run_git(project_dir: Path, args: list[str]) -> str:
    """Run a git command and return stdout, or empty string on failure."""
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=str(project_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30
        )
        return result.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return ""


def get_diff_base(since_ref: str | None = None) -> str:
    """Return the git revision used as the diff base."""
    return since_ref or "HEAD"


def get_diff_stat(project_dir: Path, since_ref: str | None = None) -> str:
    """Get git diff --stat output."""
    return run_git(project_dir, ["diff", "--stat", get_diff_base(since_ref)])


def get_diff_name_status(project_dir: Path, since_ref: str | None = None) -> list[dict]:
    """Get per-file change summary as a list of {file, status} dicts.

    Status codes: A=added, M=modified, D=deleted, R=renamed, ??=untracked
    """
    # Tracked changes
    output = run_git(project_dir, ["diff", "--name-status", get_diff_base(since_ref)])
    files = []
    if output:
        for line in output.split("\n"):
            line = line.strip()
            if not line:
                continue
            parts = line.split("\t", 1)
            if len(parts) == 2:
                status_code, filepath = parts
                status_map = {"A": "Added", "M": "Modified", "D": "Deleted",
                              "R": "Renamed", "C": "Copied", "T": "Type Changed"}
                files.append({
                    "file": filepath,
                    "status": status_map.get(status_code[0], status_code)
                })

    # Untracked files (new files not yet staged)
    untracked = run_git(project_dir, ["ls-files", "--others", "--exclude-standard"])
    if untracked:
        for f in untracked.split("\n"):
            f = f.strip()
            if f:
                files.append({"file": f, "status": "New (untracked)"})

    # Filter out tool's own output files
    files = [f for f in files if not f["file"].startswith(EXCLUDE_PREFIXES)]

    return files


def get_diff_numstat(
    project_dir: Path,
    since_ref: str | None = None,
) -> dict[str, tuple[int, int]]:
    """Get per-file additions/deletions via git diff --numstat.

    Returns dict mapping filename to (additions, deletions) tuple.
    """
    output = run_git(project_dir, ["diff", "--numstat", get_diff_base(since_ref)])
    result = {}
    if output:
        for line in output.split("\n"):
            line = line.strip()
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) == 3:
                try:
                    adds = int(parts[0]) if parts[0] != "-" else 0
                    dels = int(parts[1]) if parts[1] != "-" else 0
                    result[parts[2]] = (adds, dels)
                except ValueError:
                    pass
    return result


def get_session_commits(project_dir: Path, since_ref: str | None = None) -> list[str]:
    """Get recent commit messages. If since_ref is given, only commits after that ref."""
    args = ["log", "--oneline", "-20"]
    if since_ref:
        args.append(f"{since_ref}..HEAD")
    output = run_git(project_dir, args)
    if not output:
        return []
    return [line.strip() for line in output.split("\n") if line.strip()]


# --- Parsing helpers ---

def parse_list(value: str | None) -> list[str]:
    """Parse comma or pipe separated list."""
    if not value:
        return []
    sep = "|" if "|" in value else ","
    return [item.strip() for item in value.split(sep) if item.strip()]


def parse_kv_list(value: str | None, default_key: str = "") -> list[dict]:
    """Parse 'key=value|key=value' or 'key=value:extra|...' format.

    Returns list of dicts with keys appropriate to the data type.
    """
    if not value:
        return []
    results = []
    for item in value.split("|"):
        item = item.strip()
        if not item:
            continue
        if "=" in item:
            key, val = item.split("=", 1)
            entry = {"text": key.strip(), "detail": val.strip()}
        else:
            entry = {"text": item, "detail": ""}
        results.append(entry)
    return results


# --- Index management ---

def update_index(log_dir: Path, session_id: str, session_data: dict) -> None:
    """Update .session-diff/index.json with the new session."""
    index_path = log_dir / "index.json"
    if index_path.exists():
        index = json.loads(index_path.read_text(encoding="utf-8"))
    else:
        index = {
            "project": log_dir.parent.name,
            "created": datetime.now().strftime("%Y-%m-%d"),
            "sessions": [],
            "total_sessions": 0,
            "total_files_changed": 0,
            "tags_summary": {}
        }

    if session_id not in index["sessions"]:
        index["sessions"].append(session_id)
    index["total_sessions"] = len(index["sessions"])
    index["total_files_changed"] = index.get("total_files_changed", 0) + len(
        session_data.get("files_changed", [])
    )
    index["updated"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    # Update tag summary
    for tag in session_data.get("tags", []):
        index.setdefault("tags_summary", {})
        index["tags_summary"][tag] = index["tags_summary"].get(tag, 0) + 1

    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")


# --- Report generation ---

def generate_report(
    project_dir: Path,
    summary: str,
    tasks: list[str],
    decisions: list[str],
    errors: list[dict],
    pending: list[str],
    tags: list[str],
    duration: float = 0.0,
    session_id: str | None = None,
    since_ref: str | None = None,
) -> str:
    """Generate a complete session audit report in Markdown."""

    # Capture git data
    diff_stat = get_diff_stat(project_dir, since_ref)
    files_changed = get_diff_name_status(project_dir, since_ref)
    numstat = get_diff_numstat(project_dir, since_ref)

    timestamp = datetime.now()
    ts_str = timestamp.strftime("%Y%m%d_%H%M%S")
    session_id = session_id or f"s_{ts_str}"

    total_adds = sum(v[0] for v in numstat.values())
    total_dels = sum(v[1] for v in numstat.values())

    lines = []
    # Title
    lines.append(f"# Session Audit -- {timestamp.strftime('%Y-%m-%d %H:%M')}")
    lines.append("")

    # Overview
    lines.append("## Overview")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|--------|-------|")
    lines.append(f"| Session ID | {session_id} |")
    if duration > 0:
        lines.append(f"| Duration | {duration:.0f} min |")
    lines.append(f"| Files changed | {len(files_changed)} |")
    if total_adds or total_dels:
        lines.append(f"| Lines | +{total_adds} -{total_dels} |")
    lines.append(f"| Summary | {summary} |")
    lines.append("")

    # Tasks completed
    if tasks:
        lines.append("## Tasks Completed")
        lines.append("")
        for i, task in enumerate(tasks, 1):
            lines.append(f"{i}. {task}")
        lines.append("")

    # Files changed
    if files_changed:
        lines.append("## Files Changed")
        lines.append("")
        lines.append("| File | Status | Additions | Deletions |")
        lines.append("|------|--------|-----------|-----------|")
        for f in files_changed:
            fname = f["file"]
            status = f["status"]
            adds, dels = numstat.get(fname, (0, 0))
            adds_str = f"+{adds}" if adds else "-"
            dels_str = f"-{dels}" if dels else "-"
            lines.append(f"| {fname} | {status} | {adds_str} | {dels_str} |")
        lines.append("")

    # Key decisions
    if decisions:
        lines.append("## Key Decisions")
        lines.append("")
        for d in decisions:
            if "=" in d:
                decision, rationale = d.split("=", 1)
                lines.append(f"- **{decision.strip()}**: {rationale.strip()}")
            else:
                lines.append(f"- {d}")
        lines.append("")

    # Errors & resolutions
    if errors:
        lines.append("## Errors & Resolutions")
        lines.append("")
        lines.append("| Error | Category | Resolution |")
        lines.append("|-------|----------|------------|")
        for e in errors:
            text = e.get("text", "")
            detail = e.get("detail", "")
            if ":" in detail:
                cat, resolution = detail.split(":", 1)
            else:
                cat, resolution = "unknown", detail
            lines.append(f"| {text} | {cat} | {resolution} |")
        lines.append("")

    # Pending items
    if pending:
        lines.append("## Pending Items")
        lines.append("")
        for p in pending:
            if "=" in p:
                task, reason = p.split("=", 1)
                lines.append(f"- **{task.strip()}** -- {reason.strip()}")
            else:
                lines.append(f"- {p}")
        lines.append("")

    # Tags
    if tags:
        lines.append("## Tags")
        lines.append("")
        lines.append(" ".join(f"`{t}`" for t in tags))
        lines.append("")

    # Git diff stat (raw output)
    if diff_stat:
        lines.append("## Git Diff Summary")
        lines.append("")
        lines.append("```")
        lines.append(diff_stat)
        lines.append("```")
        lines.append("")

    # Report footer
    lines.append("---")
    lines.append(f"*Report generated by session-diff at {timestamp.strftime('%Y-%m-%d %H:%M:%S')}*")
    lines.append("")

    report = "\n".join(lines)

    # Prepare session data for index
    session_data = {
        "session_id": session_id,
        "timestamp": timestamp.isoformat(),
        "duration_minutes": duration,
        "summary": summary,
        "tasks": tasks,
        "files_changed": [f["file"] for f in files_changed],
        "tags": tags,
        "lines_added": total_adds,
        "lines_deleted": total_dels,
    }

    # Write report and update index
    log_dir = project_dir / LOG_DIR
    date_dir = log_dir / "sessions" / timestamp.strftime("%Y-%m-%d")
    date_dir.mkdir(parents=True, exist_ok=True)

    report_path = date_dir / f"{session_id}.md"
    report_path.write_text(report, encoding="utf-8")

    update_index(log_dir, session_id, session_data)

    # Print the report to stdout as well
    print(report)
    print(f"\nReport saved: {report_path}")

    return report


# --- CLI ---

def main():
    parser = argparse.ArgumentParser(
        description="Generate a session audit report combining git diff + AI context"
    )
    parser.add_argument("--project-dir", required=True, help="Project root directory")
    parser.add_argument("--summary", required=True, help="One-line session summary")
    parser.add_argument("--tasks", help="Completed tasks, pipe-separated")
    parser.add_argument("--decisions", help="Key decisions: 'decision=rationale|...'")
    parser.add_argument("--errors", help="Errors: 'description=category:resolution|...'")
    parser.add_argument("--pending", help="Pending items: 'task=reason|...'")
    parser.add_argument("--tags", help="Tags, comma-separated")
    parser.add_argument("--duration", type=float, default=0.0, help="Session duration in minutes")
    parser.add_argument("--session-id", help="Custom session ID (auto-generated if omitted)")
    parser.add_argument("--since", help="Git ref to diff against (default: HEAD)")

    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    if not project_dir.exists():
        print(f"Error: project directory not found: {project_dir}", file=sys.stderr)
        return 1

    generate_report(
        project_dir=project_dir,
        summary=args.summary,
        tasks=parse_list(args.tasks),
        decisions=parse_list(args.decisions),
        errors=parse_kv_list(args.errors),
        pending=parse_list(args.pending),
        tags=parse_list(args.tags),
        duration=args.duration,
        session_id=args.session_id,
        since_ref=args.since,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
