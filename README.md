# Session Diff

<p align="center">
  <b>Automated session audit for AI-assisted coding</b><br>
  Captures file changes, task summaries, and key decisions from every session
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/platform-cross--platform-lightgrey.svg" alt="Platform">
</p>

---

[中文文档](README.zh-CN.md)

## What is this?

Session Diff solves a simple but universal pain point in AI-assisted coding: **after a long session, you have no idea what the AI actually changed.**

It captures a structured audit of every AI coding session by combining two sources of truth:

- **Git diff** — objective file changes (which files, how many lines)
- **Session context** — task descriptions, decisions made, errors encountered, pending items

The result is a single Markdown report that answers "what just happened in this session?"

> If you use AI coding tools and want a clean audit trail of every session -- this is for you.

## Quick Start

```bash
git clone https://github.com/lhao17202-hue/session-diff-skill.git
cd session-diff-skill
# Pure Python -- no pip install needed, Python 3.9+ only
```

### Three Steps

```bash
# 1. Initialize (once per project)
python scripts/setup.py --project-dir ~/my-project

# 2. Do your AI coding session...

# 3. Generate the session audit
python scripts/session_diff.py --project-dir ~/my-project \
  --summary "Implemented JWT auth and fixed navbar responsive layout" \
  --tasks "Create login API|Configure JWT middleware|Fix navbar CSS for Safari" \
  --decisions "Use JWT over Session=stateless scales better for microservices" \
  --errors "JWT secret missing=config:added to .env with startup validation" \
  --pending "Frontend login page=waiting on design mockups" \
  --tags "auth,backend,bugfix"
```

Use `--since <git-ref>` when you want the report to cover changes since a
specific baseline, such as the branch point or the previous handoff commit.

## Output Example

```markdown
# Session Audit -- 2026-07-15 14:30

## Overview
| Metric | Value |
|--------|-------|
| Session ID | s_20260715_143000 |
| Files changed | 5 |
| Lines | +120 -45 |
| Summary | Implemented JWT auth and fixed navbar responsive layout |

## Tasks Completed
1. Create login API
2. Configure JWT middleware
3. Fix navbar CSS for Safari

## Files Changed
| File | Status | Additions | Deletions |
|------|--------|-----------|-----------|
| src/auth/login.ts | Modified | +45 | -10 |
| src/middleware/auth.ts | Added | +60 | -0 |
| src/components/Nav.tsx | Modified | +15 | -35 |

## Key Decisions
- **Use JWT over Session**: stateless scales better for microservices

## Errors & Resolutions
| Error | Category | Resolution |
|-------|----------|------------|
| JWT secret missing | config | added to .env with startup validation |

## Git Diff Summary
```
 src/auth/login.ts      | 55 ++++++++++++++++++++------------
 src/middleware/auth.ts  | 60 ++++++++++++++++++++++++++++++++++
 src/components/Nav.tsx  | 50 ++++++++++++-----------------
 3 files changed, 120 insertions(+), 45 deletions(-)
```
```

See [`examples/`](examples/) for more complete output samples.

## How It Works

```
AI Coding Session Ends
        |
        v
  git diff --stat HEAD    -->  objective file changes
  git diff --name-status  -->  per-file status
        |
        v
  + AI-provided context   -->  tasks, decisions, errors
        |
        v
  Structured Markdown     -->  .session-diff/YYYY-MM-DD/s_{time}.md
```

The split is intentional: git provides the objective facts (what files changed), the AI provides the context (why, what was decided, what went wrong). Together they create a complete audit trail.

## Data Storage

All reports are stored under `.session-diff/` in your project root:

```
.session-diff/
├── sessions/
│   └── YYYY-MM-DD/
│       └── s_{timestamp}.md    (audit report)
└── index.json                  (session index)
```

Add `.session-diff/` to your `.gitignore` to keep audit reports local.

## Integration

Session Diff is tool-agnostic. You can use it with any AI coding assistant:

| Method | How |
|--------|-----|
| Manual | Run `session_diff.py` at the end of each session |
| Git Hook | Configure a post-commit hook to auto-generate reports |
| AI Tool Hook | Wire it into your assistant's post-session hook |
| Cron | Schedule daily audit summaries |

## Project Structure

```
session-diff-skill/
├── README.md
├── README.zh-CN.md
├── SKILL.md                    # AI Skill definition
├── scripts/
│   ├── session_diff.py         # Main audit report generator
│   └── setup.py                # Project initialization
└── examples/                   # Sample output
```

## Use Cases

- Individual developers using AI coding assistants who want an audit trail
- Teams that need to review what AI tools changed in the codebase
- Open source maintainers documenting AI-assisted contributions
- Anyone who wants to answer "what did the AI just do to my project?"

## Contributing

Issues and PRs welcome. See [CONTRIBUTING.md](CONTRIBUTING.md)

## License

MIT (c) [lhao17202-hue](https://github.com/lhao17202-hue)
