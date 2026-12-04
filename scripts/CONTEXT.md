# CONTEXT.md

- `scripts/` holds repository sync and automation scripts; follow [../AGENTS.md](../AGENTS.md).
- Syntax-check shell scripts with `bash -n` and Python scripts with `python3 -m py_compile` before running them.
- Prefer `--dry-run` or a temporary directory before running commands that mutate repository state.
- Preserve path contracts between `launchd` wrappers (`install_auto_sync_launchd.sh`, `uninstall_auto_sync_launchd.sh`) and `sync_repo.sh` / `auto_sync_daemon.py`.
