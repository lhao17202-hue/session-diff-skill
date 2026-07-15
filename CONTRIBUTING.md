# Contributing

Thanks for your interest in Session Diff. Here is how to contribute.

## Submitting Issues

- Use a clear title that describes the problem
- Include steps to reproduce, expected behavior, and actual behavior
- For feature requests, describe the use case and expected outcome

## Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Commit using conventional prefixes:
   - `Add:` for new features
   - `Fix:` for bug fixes
   - `Docs:` for documentation
   - `Refactor:` for code restructuring
   - `Improve:` for enhancements to existing features
5. Push and open a PR

## Local Development

```bash
git clone https://github.com/lhao17202-hue/session-diff-skill.git
cd session-diff-skill

# Initialize a test project
python scripts/setup.py --project-dir ./test-project

# Make some changes and generate an audit
echo "test" >> ./test-project/test.txt
git -C ./test-project add -A
python scripts/session_diff.py --project-dir ./test-project \
  --summary "Test session" --tasks "Test task" --tags "test"
```

## Code Style

- Python 3.9+ compatible
- Use `pathlib` over `os.path`
- Use type hints for function signatures
- JSON output with `ensure_ascii=False` for readable Unicode
