---
name: session-diff
description: Automated session audit for AI-assisted coding. Captures file changes, task summaries, and key decisions from every AI coding session, then generates a structured audit report. Use this skill whenever the user wants to know what was done in the current session — triggers include "session diff", "audit this session", "what did we do", "what changed", "session summary", "generate session report", "record this session", or any request to review or document the work completed during the current AI coding session.
---

# Session Diff — AI Coding Session Audit

## Overview

Session Diff captures a structured audit of every AI coding session. It combines two sources of truth:

- **Git diff** — objective file changes (what files, how many lines)
- **AI summary** — contextual task descriptions (what was done, why, what decisions were made)

The result is a single Markdown report that answers "what just happened in this session?"

## Workflow

When the user asks for a session diff (or at the end of a session), follow these steps:

### Step 1: Capture file changes from Git

Run these commands in the project directory:

```bash
git diff --stat HEAD
git diff --name-status HEAD
git status --short
```

Also check for untracked files that were created during the session:

```bash
git ls-files --others --exclude-standard
```

If the user gives a baseline branch, commit, or tag, pass it through as
`--since <git-ref>` so the report describes changes since that baseline rather
than only the unstaged/uncommitted diff against `HEAD`.

### Step 2: Summarize the session from context

Based on the conversation that just happened, summarize:

- **Tasks completed** — what did the user ask for, and what got done
- **Key decisions** — any architectural choices, trade-offs, or design decisions made
- **Errors encountered** — what broke, and how it was fixed
- **Pending items** — what was started but not finished, and why

Be specific. Reference actual file paths, function names, and error messages.

### Step 3: Generate the audit report

Use the `scripts/session_diff.py` script to generate a formatted Markdown report:

```bash
python <skill-path>/scripts/session_diff.py \
  --project-dir <project-root> \
  --summary "<one-line session summary>" \
  --tasks "<task1>|<task2>|<task3>" \
  --decisions "<decision1=rationale>|<decision2=rationale>" \
  --errors "<error1=category:resolution>|<error2=category:resolution>" \
  --pending "<task1=reason>|<task2=reason>" \
  --tags "<tag1>,<tag2>" \
  --since "<git-ref>"
```

The script will:
1. Capture `git diff` data automatically
2. Merge it with the provided context
3. Generate a structured Markdown report
4. Save it to `.session-diff/YYYY-MM-DD/s_{timestamp}.md`
5. Update `.session-diff/index.json`

### Step 4: Present the report to the user

After generation, show the user:
- The report file path
- A brief summary of what was captured
- Any files that were created outside of git tracking (if any)

## Output Format

Each session audit report follows this structure:

```markdown
# Session Audit — {timestamp}

## Overview
- Duration: {minutes}
- Files changed: {count}
- Lines: +{additions} -{deletions}

## Tasks Completed
1. Task description with file references

## Files Changed
| File | Status | Changes |
|------|--------|---------|
| src/auth/login.ts | Modified | +15 -3 |

## Key Decisions
- Decision with rationale

## Errors & Resolutions
- Error description → Resolution

## Pending Items
- Task not completed — reason

## Git Diff Summary
(verbatim git diff --stat output)
```

## Script Reference

| Script | Purpose |
|--------|---------|
| `scripts/session_diff.py` | Main audit report generator |
| `scripts/setup.py` | Initialize `.session-diff/` directory and optional hook config |

## Best Practices

1. **Run at natural checkpoints** — end of a feature, before switching context, or when the user asks "what did we do"
2. **Be specific in summaries** — mention actual file names, function names, and error messages
3. **Record decisions with rationale** — the "why" is more valuable than the "what" for future reference
4. **Keep reports focused** — one session = one report. If the session was long, focus on the key outcomes
5. **Don't skip the errors** — recording what went wrong and how it was fixed is as important as recording successes
