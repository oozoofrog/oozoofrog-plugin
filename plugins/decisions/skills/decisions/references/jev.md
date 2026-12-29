# TypeSafe Jev requests and key storage

`jev-client` is a Swift command for the TypeSafe System One API. Run `jev-client` without arguments for the full usage.

## Keys

`jev-client` stores the keys for both providers in the macOS Keychain. It writes them through `security -i` on stdin, so they never appear in a process list.

| Key | Keychain entry | Lookup order |
| --- | --- | --- |
| `typesafe` | `local.jev-client` / `typesafe` | `TYPESAFE_API_KEY`, Keychain, legacy `~/.typesafeai` |
| `openai` | `local.openai-decisions` / `openai` | see [openai.md](openai.md#credentials) |

- In a host with a secret-input tool that writes a file (T3 Code: `request_secret` with `delivery: "file"`), run `jev-client key set typesafe --file "<file>"` (or `openai`).
- In a terminal the user runs `jev-client key set typesafe` (hidden prompt), or copies the key and runs `jev-client key set typesafe --pasteboard`.
- `jev-client key import-legacy` copies `~/.typesafeai` into Keychain and keeps the file for other tools.
- `jev-client key status` and `jev-client key delete typesafe|openai` manage both entries.

`jev-client models` sends one request and is the real check of the TypeSafe key.

## Request

`model` is required: `jev-latest`, or a pinned ID from `jev-client models`.

```sh
jev-client ask <<'JSON'
{"model":"jev-latest","state":"I was charged twice this month. Please refund it.",
 "questions":{
  "refund":{"type":"noul","instructions":"Is the customer asking for a refund?"},
  "tone":{"type":"choice","instructions":"What is the tone?","criteria":{"angry":"Upset or hostile","calm":"Neutral or polite"}},
  "urgency":{"type":"score","instructions":"How urgent is it?","criteria":["Can wait","This week","Today"]}}}
JSON
```

`noul` returns the probability of yes, `choice` one option with per-option probabilities and confidence, and `score` a probability-weighted position on the ordered levels. An HTTP error exits `4` with the API's message and the key redacted. `--timeout` is 1-300 seconds (default 60). Add `--long-context` when the request exceeds 64k tokens of context.

For question design, models and limits, read the live docs: [index](https://docs.typesafe.ai/llms.txt), [System One API](https://docs.typesafe.ai/api/system-one.md), [primitives](https://docs.typesafe.ai/primitives.md).
