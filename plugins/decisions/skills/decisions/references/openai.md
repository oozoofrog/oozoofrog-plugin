# OpenAI Decisions requests

`openai-decisions` needs `python3` and the official OpenAI CLI 1.51.2 or later. It converts the request below into `openai decisions create --format json` and prints the CLI's response unchanged. `gpt-6-luna` is the supported Decisions model. If the command cannot run, call the official CLI directly as described in [openai-cli.md](openai-cli.md).

## Request

- `state`: explicit text, a JSON object, or a JSON array. Arrays are wrapped as `{"items": [...]}`; arrays never become conversation instructions.
- `questions`: 1–400 independent questions with unique `name`, `type`, and `instructions`. `name` is required here even though the API treats it as optional, so answers can be matched. `instructions` is text, or the API's list of `input_text`/`input_image` parts when a question needs its own image.
- `predicate`: estimates whether the stated condition holds.
- `choice`: add 2–255 `choices`, each with a unique string/boolean `value` and optional `description`.
- `score`: add 2–10 `levels`, ordered low to high, with `label` and optional `description`. Scores are probability-weighted zero-based indices, not arbitrary 1–10 ratings.
- Optional `image_urls`: public HTTP(S) image URLs or base64 data URLs. Local files go through repeated `--image /absolute/path.png` (PNG, JPEG, GIF, WebP).
- Optional `timeout_seconds`: 1–300, default 60. The wrapper does not retry a timed-out request. The official CLI itself may retry transient errors (HTTP 408, 429, 5xx) within one invocation and offers no option to turn that off. Request size limit is 8 MiB.
- Optional `prompt_cache_key`, `prompt_cache_options`, and `safety_identifier` are passed to the CLI unchanged.
- A native request (`model`, `input`, `questions`) is also accepted and passed through.

```sh
openai-decisions create <<'JSON'
{"state":"결제가 두 번 됐습니다. 환불해주세요.","questions":[{"type":"predicate","name":"refund","instructions":"고객이 환불을 요청하는가?"}]}
JSON
```

For a prepared request use `openai-decisions create --input /absolute/request.json`, with `--image /absolute/image.png` for image evidence. Invalid questions fail before any API call.

## Credentials

Order: `OPENAI_API_KEY`, macOS Keychain service `local.openai-decisions` / account `openai`, then the existing `com.kakao.mac-cu.decisions` / `openai` entry. `openai-decisions status` reports the CLI path, its version and the credential source by name.

Keychain is read with `security find-generic-password`, and the key reaches the OpenAI CLI only through its process environment. Keychain credentials are restricted to `https://api.openai.com/v1`: when `OPENAI_API_KEY` is unset and `OPENAI_BASE_URL` names another origin, the command fails before reading Keychain. ChatGPT and Codex login tokens are not API keys.

Sources: [Decisions guide](https://developers.openai.com/api/docs/guides/decisions), [API reference](https://developers.openai.com/api/reference/resources/decisions/methods/create).
