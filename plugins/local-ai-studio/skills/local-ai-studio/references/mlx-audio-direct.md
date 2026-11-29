# Direct MLX-Audio Qwen3 workflow

Read when a task or project calls the MLX-Audio Qwen3 models directly instead of through `ai tts` or `ai transcribe`. Typical tasks are batch voice cloning, word-level forced alignment, or timing a caption cue. The LocalAIHub CLI does not expose the forced aligner. Follow the user's selected environment, models and paths.

## Discover the runtime

On the reference Mac these paths are discovery candidates, not defaults for other machines:

| Item | Reference path | Check |
| --- | --- | --- |
| Python environment | `/Volumes/eyedisk/AI/Environments/mlx-audio-py312/bin/python` | `importlib.metadata.version("mlx-audio")` (0.5.5 on 2026-11-30) |
| Launchers | `/Volumes/eyedisk/AI/bin/qwen3-tts`, `/Volumes/eyedisk/AI/bin/qwen3-asr` | Read the script: it sets the Hugging Face caches under `/Volumes/eyedisk/AI/Cache` and calls `mlx_audio.tts.generate` or `mlx_audio.stt.generate` |
| Models | `/Volumes/eyedisk/AI/Models/MLX-Audio/` | List the folder before a run |

Models in that folder:

| Folder | Role |
| --- | --- |
| `Qwen3-TTS-12Hz-1.7B-Base-8bit` | Voice cloning from an authorized reference recording and its exact transcript |
| `Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit` | Preset voices such as `Sohee` |
| `Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit` | A voice described by an instruction |
| `Qwen3-ASR-1.7B-8bit`, `Qwen3-ASR-0.6B-8bit` | Speech recognition |
| `Qwen3-ForcedAligner-0.6B-8bit` | Word timestamps for known text |

Set `HF_HUB_OFFLINE=1` when the model folders are local so that a run does not reach the network.

## Restore a missing model

A storage cleanup can remove a model folder. Search the mounted volumes and any storage manifest first. If the folder is gone, tell the user the model, source and size, then restore it to the same path with the environment's `huggingface_hub`:

```sh
HF_HOME=/Volumes/eyedisk/.cache/huggingface TMPDIR=/Volumes/eyedisk/tmp \
  "$PY" -c "from huggingface_hub import snapshot_download; snapshot_download('mlx-community/Qwen3-ForcedAligner-0.6B-8bit', local_dir='$MODELS/Qwen3-ForcedAligner-0.6B-8bit')"
```

The aligner is about 1.2 GB. Keep weights out of this skills repository.

## Force-align words to known text

Crop the cue to 16 kHz mono first. Give the aligner the **spoken** text, not a display caption. For example, pass "포 아이 인" when the caption shows `for i in`.

```python
from mlx_audio.stt.utils import load_model
aligner = load_model(ALIGNER_PATH)
result = aligner.generate(audio=cue_wav_16k, text=spoken_text, language="Korean")
words = [(t.text, float(t.start_time), float(t.end_time)) for t in result.items]
```

Times are relative to the crop. Add the crop start to place a word in the full audio. A word can come back merged with a particle (`이입니다`) or with a slightly early start. Check the timing against the waveform or by listening before you call it exact.

## Project integration: swift-evolutions

`/Volumes/eyedisk/develop/content/swift-evolutions` uses this runtime for every Korean narration.

- `pnpm evo voice <id> --tts qwen3-clone` writes a job file and runs `scripts/qwen3_tts_batch.py` with the environment above. It clones the registered voice in `secrets/voice-profile/` with the Base model. Then it aligns each sentence with the ForcedAligner.
- The aligner is mandatory for cloned Korean sentences that end in 다. The batch script uses the aligned pause to release the final vowel and to remove the disposable opening lead-in. Without the aligner the command stops.
- The project reads overrides from `MLX_AUDIO_PYTHON`, `QWEN3_TTS_BASE_MODEL`, `QWEN3_TTS_CUSTOM_MODEL`, `QWEN3_TTS_DESIGN_MODEL`, `QWEN3_ALIGNER_MODEL`, `QWEN3_ASR_BIN`, `QWEN3_TTS_VOICE` and `QWEN3_TTS_USE_ALIGNER` (see `src/config/env.ts`).
- Code-highlight and on-screen output timing (`direction.references[].offsetSec`, `consoleOutput` cues) comes from aligning each caption cue of the final audio as shown above. Offsets are relative to the cue start in `audio/<format>/manifest.json`.

## Verify

- Report the model path and version that ran.
- For synthesis, check that each scene file exists, decodes and has the expected duration.
- For alignment, report the words and times you used and how you checked them.
- Listening quality, including the released final vowel and hiss, still needs human review.
