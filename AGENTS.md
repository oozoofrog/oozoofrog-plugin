# AGENTS.md

- Verify changes with `python3 -I -S -B -m unittest discover -s scripts/tests -v` (add `-X utf8` on Windows) and `git diff --check`; universal distribution, link, metadata, personal-path, and executable-bit checks live there.
- Keep local checks, remote catalog publication, installed state, fresh-session exposure, and runtime behavior separate; preserve unrelated files and retired user data.
- Turn recurring failure modes into tests or lints, not new prose.
- Report: changed files, validation commands executed, and remaining manual follow-up or risks.
