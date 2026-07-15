# Changelog

All notable changes to this project are documented here.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [1.0.0] -- 2026-07-15

### Added
- `session_diff.py` -- core audit report generator combining git diff + session context
- `setup.py` -- project initialization script creating `.session-diff/` directory
- Git integration: captures `git diff --stat`, `git diff --name-status`, untracked files
- Structured Markdown output with sections for overview, tasks, files, decisions, errors, pending items
- Session index (`index.json`) auto-maintained across sessions
- Self-referential file filtering (excludes `.session-diff/` from its own reports)
- Bilingual README (EN / zh-CN)
- SKILL.md for AI assistant integration
