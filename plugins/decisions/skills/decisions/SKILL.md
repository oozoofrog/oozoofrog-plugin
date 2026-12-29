---
name: decisions
description: Ask a decision API for classifications, yes/no probabilities, or rubric scores over text, JSON, or images with the openai-decisions command (OpenAI Decisions) or the jev-client command (TypeSafe Jev, System One), and save their API keys in the macOS Keychain. Use for explicit OpenAI Decisions, Jev or TypeSafe requests, or bounded semantic judgments that benefit from measured probabilities; not for general chat or free-form extraction.
---

# Decisions

Get typed judgments with measured probabilities about supplied evidence: yes/no, one of several options, or a position on an ordered rubric. Two commands do this under one contract, and Codex and Claude Code run both the same way from the shell.

| Provider | Command | Read before the first call |
| --- | --- | --- |
| OpenAI Decisions | `openai-decisions create` | [openai.md](references/openai.md) |
| TypeSafe Jev (System One) | `jev-client ask` | [jev.md](references/jev.md) |

Use the provider the user names. Otherwise use the one whose `status` reports ready, and `openai-decisions` when both are. Each call is billed separately from the conversation's subscription.

If a command is missing, `tools/jev-client/Scripts/install.sh` in this repository installs both into `~/.local/bin` (`jev-client` needs Swift 6 and macOS 14+). `openai-decisions` also runs directly from this skill's `scripts/openai-decisions` (in Claude Code `${CLAUDE_SKILL_DIR}/scripts/openai-decisions`). This Plugin registers no MCP server, hook or tool.

## Shared contract

- Request JSON on stdin or `--input FILE`, result JSON on stdout, diagnostics on stderr. The provider's response is printed unchanged.
- Exit codes: `0` success; `2` bad arguments or request, nothing sent; `3` not ready (no key or no supported CLI), nothing sent; `4` the API call failed or timed out and may have been billed; `1` any other failure. Every nonzero code is a failure, never a "no" answer.
- `status` makes no network call, names the credential source, prints `"ready"` and `"contract": 1`, and exits `3` when not ready. It does not prove API access.
- `--summary` prints one shape from both commands:

```json
{"contract":1,"provider":"jev","model":"...","complete":true,"usage":{"input_tokens":296},
 "answers":[{"name":"refund","type":"yesno","probability":0.98},
            {"name":"tone","type":"choice","answer":"angry","probability":0.8},
            {"name":"urgency","type":"score","answer":1.7}]}
```

`probability` is the probability of yes for `yesno` and of the selected option for `choice`; `score` is the zero-based position on the ordered levels. Match answers by name: `openai-decisions` keeps question order, `jev-client` sorts by name. A refused question is `refusal`, and an unsupported or malformed answer is `unknown`. `complete` is false when any answer is not a usable `yesno`, `choice` or `score`. Confidence is left out because the providers compute it differently; read the raw response when you need it.

Scripts and hooks treat either command as optional:

```sh
openai-decisions status >/dev/null 2>&1 || exit 0   # or: jev-client status
p=$(openai-decisions create --summary --input "$request" | jq -r '.answers[] | select(.name=="refund").probability') || exit 0
```

## Rules

- Ask independent questions about the same evidence in one request. Use separate calls when a later question depends on an earlier answer. Include an unknown or other option when it can apply.
- Send only the evidence selected for the task. Neither command collects session history or the screen.
- Never ask for a key in chat, and never put one in a command argument, log, config or skill file. Save keys with `jev-client key set typesafe|openai` as described in [jev.md](references/jev.md#keys).
- Do not retry a timed-out call automatically, and do not replace a failed call with the conversation model's own judgment.
- Report the actual answers and usage. A refusal stays a refusal. Probabilities are estimates, not accuracy guarantees or permission to act; calibrate thresholds on labeled examples before automating.
