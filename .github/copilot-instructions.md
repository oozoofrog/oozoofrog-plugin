# Review instructions

When reviewing a pull request, report only defects with a concrete trigger and consequence. Skip style preferences and generic hardening.

Distribution, link, personal-path, symlink, UI-metadata, and executable-bit checks run in `scripts/tests/`. Focus manual review on:

- **Secrets:** API keys never appear in command arguments, logs, error output, test fixtures with real values, or committed files. Keychain writes go through stdin.
- **Billing:** network calls to paid APIs are never retried silently. A timeout or failure is reported, not turned into a negative answer.
- **Changelog & scope:** user-visible changes include a top-level `CHANGELOG.md` entry, and removing a Plugin also drops its dedicated tests and stale installation instructions.
