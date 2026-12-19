# Plugin installation

## Claude Code

저장소 루트의 `.claude-plugin/marketplace.json`은 Codex marketplace(`.agents/plugins/marketplace.json`)와 같은 Plugin 목록을 Claude Code에 제공합니다. 각 Plugin의 `.claude-plugin/plugin.json`은 Codex 매니페스트와 이름·버전·설명을 공유하고, `skills/` 디렉터리를 그대로 사용합니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install <plugin>@oozoofrog-plugin
claude plugin marketplace update oozoofrog-plugin
```

푸시하지 않은 checkout은 저장소 루트에서 `claude plugin marketplace add "$PWD"`로 등록합니다. 설치 후 Claude Code를 다시 시작해야 스킬과 MCP 서버가 로드됩니다.

MCP를 포함한 `swift-intelligence`와 `winpilot`은 Claude 매니페스트에 `${CLAUDE_PLUGIN_ROOT}` 기준의 MCP 설정을 따로 둡니다. Codex용 `.mcp.json`의 상대 경로는 Claude Code에서 Plugin 위치로 해석되지 않기 때문입니다. 두 설정의 실행 명령과 인자는 함께 갱신합니다. Codex 전용 `interface` 메타데이터와 `agents/openai.yaml`은 Claude Code에서 사용하지 않으며, `$<skill>` 대신 `/<plugin>:<skill>` 또는 설명 기반 자동 로드를 사용합니다.

## Retired Plugins

`auto-flow`와 `guided-execution`은 폐기하여 더 이상 게시하지 않습니다. 여러 단계의 계획·분담·검증 작업에는 [graph-flow](https://github.com/oozoofrog/graph-flow)를 사용하세요. `evidence-first-engineering`도 폐기했습니다. 검증·근본 원인 수정·보고 방식은 [fstack](#fstack)이 이어받고, 코드 스타일은 프로젝트 관례를 따릅니다. 기존 설치본은 `claude plugin uninstall evidence-first-engineering@oozoofrog-plugin`과 `codex plugin remove evidence-first-engineering@oozoofrog-plugin`으로 제거합니다. 기존 설치본은 호스트의 Plugin 제거 기능으로 정리하세요. Codex에서는 제거 기능으로 설정과 캐시를 함께 정리합니다. Marketplace 항목 삭제만으로 설치본이 제거되지는 않습니다. `.agent-loop/` 작업 기록과 `_context/` 인계 문서 등 사용자 데이터는 보존합니다.

### Graph Flow migration

Remove the old installation through your host, then install from the marketplace in the [standalone repository](https://github.com/oozoofrog/graph-flow). Project `.graph-flow/` folders retain their run data.

Claude Code

```sh
claude plugin marketplace add oozoofrog/graph-flow
claude plugin install graph-flow@graph-flow
```

Codex

```sh
codex plugin marketplace add oozoofrog/graph-flow
codex plugin add graph-flow@graph-flow
```

## Hillclimb Orchestrator

`hillclimb-orchestrator@oozoofrog-plugin` 0.1.0은 [Hillclimb Orchestrator 스킬](../plugins/hillclimb-orchestrator/skills/hillclimb-orchestrator/SKILL.md), [프롬프트·명령 템플릿](../plugins/hillclimb-orchestrator/skills/hillclimb-orchestrator/references/prompt-templates.md), 표준 라이브러리만 쓰는 읽기 전용 쿼터 확인 스크립트(`scripts/check-hillclimb-quota.py`)를 설치합니다. 훅과 MCP 서버는 없습니다.

```sh
codex plugin add hillclimb-orchestrator@oozoofrog-plugin
# Claude Code
claude plugin install hillclimb-orchestrator@oozoofrog-plugin
```

`scripts/check-hillclimb-quota.py`는 Python 3만 필요하며 `orca account list --json`과 `~/.gemini/antigravity-cli/quota-mirror/accounts/*.json`이 없어도 오류 없이 `unknown`으로 처리합니다. 자격증명이나 토큰 파일은 읽지 않습니다. 같은 스킬을 `~/.agents/skills/hillclimb-orchestrator` 등에 별도로 둔 경우 Plugin 설치본과 중복되지 않도록 하나만 유지하세요.

## Handoff

`handoff@oozoofrog-plugin` 0.1.2는 작업 상태를 프로젝트 안의 `_context/handoff/<브랜치>.md`에 남기는 [인계 문서 스킬](../plugins/handoff/skills/handoff/SKILL.md)과 Claude Code 훅 3개(SessionStart, PreCompact, PostCompact)를 함께 설치합니다. 훅은 `claude-hooks/hooks.json`에 있고 Claude 매니페스트만 이를 가리킵니다. Codex에서는 스킬만 사용할 수 있습니다. Python 3과 Git이 필요하며, macOS에서는 `xcode-select --install`로 함께 설치됩니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install handoff@oozoofrog-plugin
```

설치 후 Claude Code를 다시 시작해야 훅이 적용됩니다. 같은 스크립트를 `~/.claude/skills/handoff`와 `settings.json` 훅으로 직접 설치한 적이 있다면 둘 중 하나만 남깁니다. 둘 다 있으면 훅이 두 번 실행됩니다. 정리 기간은 환경 변수(`HANDOFF_STALE_DAYS`, `HANDOFF_STALE_COMMITS`, `HANDOFF_KEEP_COMPACT_DAYS`, `HANDOFF_KEEP_ARCHIVE_DAYS`)로 바꿉니다.

## Korean Tech Writing

`korean-tech-writing@oozoofrog-plugin` 0.1.0은 스킬 2개를 설치합니다. [korean-tech-writing](../plugins/korean-tech-writing/skills/korean-tech-writing/SKILL.md)은 한국어 개발 문서를 쓰고, [pr-suggest](../plugins/korean-tech-writing/skills/pr-suggest/SKILL.md)는 PR 개선안을 suggestion 리뷰로 올립니다. 훅과 MCP 서버는 없습니다. `pr-suggest`에는 Python 3과 Git이 필요합니다. 호스트에 PR 도구가 없으면 GitHub CLI(`gh`)도 필요합니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install korean-tech-writing@oozoofrog-plugin
```

## Tech Blog Writing

`tech-blog-writing@oozoofrog-plugin` 0.1.1은 [기술 블로그 글쓰기 스킬](../plugins/tech-blog-writing/skills/tech-blog-writing/SKILL.md)과 표준 라이브러리만 쓰는 Python 스크립트 1개(`check_parity.py`)를 설치합니다. 훅과 MCP 서버는 없습니다. Claude Code와 Codex에서 같은 스킬을 씁니다. 한국어·영어 글의 숫자와 코드를 맞춰 볼 때만 Python 3이 필요합니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install tech-blog-writing@oozoofrog-plugin
```

## Dev SNS Launch

`dev-sns-launch@oozoofrog-plugin` 0.1.0은 [개발자 SNS 홍보·런칭 스킬](../plugins/dev-sns-launch/skills/dev-sns-launch/SKILL.md)과 표준 라이브러리 Python 가드레일 린터(`scripts/sns_guard.py`)를 설치합니다. 훅과 MCP 서버는 없습니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install dev-sns-launch@oozoofrog-plugin
```

개인 핸들·자산 목록·서브레딧 규칙·JSONL 원장은 공개 저장소가 아닌 `~/.config/dev-sns-launch/profile.json`에 둡니다([예시 파일](../plugins/dev-sns-launch/skills/dev-sns-launch/examples/profile.example.json)).

## Unslop

`unslop@oozoofrog-plugin` 0.2.0은 23개 로캘(`de-CH` 포함 24개 표준 태그)을 지원하는 [다국어 슬롭 검사·교정 스킬](../plugins/unslop/skills/unslop/SKILL.md)과 표준 라이브러리 Python 3 린터(`scripts/unslop_lint.py`)를 설치합니다. 훅과 MCP 서버는 없습니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install unslop@oozoofrog-plugin
# 또는 Codex
codex plugin add unslop@oozoofrog-plugin
```

Cursor에서는 이 저장소의 `.cursor-plugin/marketplace.json`에서 `unslop`을 선택하고, Gemini CLI·Antigravity처럼 스킬 디렉터리를 직접 연결하는 환경에서는 `plugins/unslop/skills/unslop/`을 연결해 사용합니다. 저장소 테스트 통과, 원격 카탈로그 반영, 호스트 설치 및 활성화, 새 세션에서의 스킬 노출은 별도 상태이므로 각 단계를 따로 확인합니다.

## UX Flow Audit

`ux-flow-audit@oozoofrog-plugin` 0.1.0은 기존 제품의 동선을 실제 실행해 사용자 체감 문제 주제를 추출하고 명시적 동의 후 승인된 항목만 변경·재검증하는 [UX 동선 점검 스킬](../plugins/ux-flow-audit/skills/ux-flow-audit/SKILL.md)과 [예시·반례 참고](../plugins/ux-flow-audit/skills/ux-flow-audit/references/examples.md)를 설치합니다. 훅과 MCP 서버, 번들 스크립트는 없습니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install ux-flow-audit@oozoofrog-plugin
# 또는 Codex
codex plugin add ux-flow-audit@oozoofrog-plugin
```

Cursor에서는 이 저장소의 `.cursor-plugin/marketplace.json`에서 `ux-flow-audit`을 선택하고, Antigravity에서는 `agy plugin install ./plugins/ux-flow-audit`으로 로컬 설치할 수 있습니다. 저장소 테스트 통과, 원격 카탈로그 반영, 호스트 설치·활성화, 새 세션에서의 스킬 노출과 실제 앱 동선 검증은 별도 상태이므로 각각 확인합니다.

## Project Wiki

`project-wiki@oozoofrog-plugin` 0.1.0은 [프로젝트 위키 스킬](../plugins/project-wiki/skills/project-wiki/SKILL.md)과 표준 라이브러리만 쓰는 Python 스크립트 4개(`wiki_init.py`, `wiki_sources.py`, `wiki_lint.py`, `wiki_guides.py`)를 설치합니다. 훅과 MCP 서버는 없습니다. Claude Code와 Codex에서 같은 스킬을 씁니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install project-wiki@oozoofrog-plugin
```

프로젝트에서 "위키 만들어줘"라고 하면 `_context/wiki`에 보관함을 만듭니다. 여러 프로젝트에 걸친 교훈용 전역 보관함은 `wiki_init.py --global <폴더>`로 한 번 만들며, 경로는 `~/.config/project-wiki/config.json`에 남습니다. 보관함은 Obsidian에서 "폴더를 보관함으로 열기"로 엽니다. 대시보드는 Bases 코어 플러그인이 필요합니다.

## Model Advisor

`model-advisor@oozoofrog-plugin` 0.1.1은 [모델 선택 스킬](../plugins/model-advisor/skills/model-advisor/SKILL.md)만 설치합니다. 훅과 MCP 서버는 없습니다. 백그라운드 세션으로 넘기려면 `claude` CLI가 필요하고, 넘길 프로젝트 폴더에서 `claude`를 한 번 실행해 신뢰를 승인해 두어야 합니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install model-advisor@oozoofrog-plugin
```

같은 스킬을 `~/.claude/skills/model-advisor`에 직접 둔 적이 있다면 둘 중 하나만 남깁니다. 둘 다 있으면 같은 요청에 두 스킬이 함께 후보로 뜹니다.

## Model Fit Review

`model-fit-review@oozoofrog-plugin` 0.1.0은 [모델 적합성 검토 스킬](../plugins/model-fit-review/skills/model-fit-review/SKILL.md)과 표준 라이브러리만 쓰는 Python 스크립트를 설치합니다. 훅과 MCP 서버는 없습니다. Claude Code와 Codex에서 같은 스킬을 쓰지만, Haiku 분류기와 재실행 후보처럼 서브에이전트 모델을 고르는 단계는 Claude Code에서만 됩니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install model-fit-review@oozoofrog-plugin
```

T3 Code 상태 DB를 쓰면 스킬이 읽기 전용으로 사본을 만듭니다. 사본은 수 GB일 수 있으므로 여유 공간이 있는 위치를 고르고, 검토가 끝나면 지울지 묻습니다.

## OpenAI Decisions

`openai-decisions@oozoofrog-plugin`은 [스킬](../plugins/openai-decisions/skills/openai-decisions/SKILL.md)만 제공합니다. 스킬에 들어 있는 `scripts/openai-decisions`(Python 3)가 공식 OpenAI CLI 1.51.2 이상의 `openai decisions create`를 호출하며, Codex와 Claude Code가 같은 명령을 씁니다. 터미널에서 바로 쓰려면 이 파일을 `~/.local/bin/openai-decisions`로 링크합니다. 실행할 수 없으면 [공식 CLI 직접 호출](../plugins/openai-decisions/skills/openai-decisions/references/cli.md)을 따릅니다. Plugin 설치는 MCP 서버·API 키·과금 계정을 자동 등록하지 않습니다. API 키는 기존 비밀 입력·자격증명 저장소로 전달하고 설정 파일이나 대화에 복사하지 않습니다.

`openai-decisions` 0.3.0을 설치하려면 등록한 marketplace를 갱신한 뒤 선택한 Plugin을 추가합니다. marketplace가 없으면 먼저 `codex plugin marketplace add oozoofrog/oozoofrog-plugin --ref main`으로 등록합니다.

```sh
codex plugin marketplace upgrade oozoofrog-plugin
codex plugin add openai-decisions@oozoofrog-plugin
```

기존 standalone 스킬 별칭은 새 소스로 연결할 수 있으며 도구 실행 경로와 인증 설정은 유지합니다.

## WinPilot

Windows x64에서 `codex plugin marketplace upgrade oozoofrog-plugin` 후 `codex plugin add winpilot@oozoofrog-plugin`을 실행합니다. marketplace가 없으면 `codex plugin marketplace add oozoofrog/oozoofrog-plugin --ref main`으로 먼저 등록합니다.

WinPilot 0.5.1은 [스킬](../plugins/winpilot/skills/winpilot/SKILL.md)과 MCP 설정을 함께 제공합니다. 첫 서버 연결에서 GitHub Release의 독립 실행형 ZIP을 내려받아 SHA-256을 검증하고 `%LOCALAPPDATA%/WinPilot/0.5.1/`에 설치합니다. 별도 .NET 설치·Python·SDK는 실행에 필요하지 않습니다. 빌드·시험·오프라인 설치는 [개발 안내](../plugins/winpilot/skills/winpilot/references/development.md)를 따릅니다. unsigned 배포이며 Windows SmartScreen 승인이 필요할 수 있습니다.

기존 `windows-pilot` 실행 파일명과 7개 MCP 도구명은 유지합니다. 기존 standalone 스킬·MCP 설정·개인 캡처·원본 폴더는 자동 삭제하지 않습니다. 동일 서버를 Plugin MCP와 수동 MCP 양쪽에 등록하지 마세요. 설치 상태와 현재 대화의 도구 노출은 별도로 확인하며 새 대화에서 `$winpilot`을 호출할 수 있습니다. [검증 범위](validation/winpilot.md)를 참고하세요.

## Wild Reading Coach Builder

책이나 발췌문을 준비한 뒤 `$wild-reading-coach-builder`로 해당 판본의 독서 코치를 만듭니다. 생성 스크립트에는 Python 3.9 이상이 필요합니다. 이미 만든 코치에 새 코칭 지시문을 넣으려면 코치를 만들 때 쓴 명령에 같은 원본 파일과 `--update-coaching`을 지정해 실행합니다. 독자 기록(`PROFILE.md`)과 책 자료는 바뀌지 않고, 이전 `SKILL.md`는 `SKILL.md.previous`로 남습니다.

```sh
codex plugin add wild-reading-coach-builder@oozoofrog-plugin
# Claude Code
claude plugin install wild-reading-coach-builder@oozoofrog-plugin
```

## 기존 Plugin


```bash
codex plugin marketplace add oozoofrog/oozoofrog-plugin --ref main
codex plugin add swift-intelligence@oozoofrog-plugin
codex plugin add local-ai-studio@oozoofrog-plugin
```

2026-10-17에 저장소와 marketplace 이름을 `codex-skills`에서 `oozoofrog-plugin`으로 바꿨습니다. 현재 원격 등록 주소는 `oozoofrog/oozoofrog-plugin`이고 플러그인 선택자는 `<plugin>@oozoofrog-plugin`입니다. 개별 플러그인 이름은 유지합니다. GitHub 저장소의 이름 변경과 Codex의 marketplace·설치 식별자 변경은 별개입니다. 기존 `@codex-skills` 설치·활성화 상태와 사용자 데이터는 자동 이전하거나 삭제하지 않습니다. 새 이름으로 전환할 때는 `codex plugin list --json`의 기존 설치 목록을 확인하고 필요한 플러그인만 선택합니다. 이전 설치본이 있는 상태에서 새 선택자를 추가하면 중복 노출될 수 있습니다.

기존 자동 동기화 launchd label과 daemon lock ID는 설치된 작업의 제어 호환성을 위해 유지합니다. 이 저장소의 원격·카탈로그 이름 변경이 사용자 컴퓨터의 기존 작업을 재설치하거나 다른 checkout을 이동시키지는 않습니다.

이미 등록한 원격 marketplace는 `codex plugin marketplace upgrade oozoofrog-plugin`로 snapshot을 갱신한 뒤 설치합니다. 로컬 checkout marketplace를 사용하는 경우에는 그 source를 확인한 뒤 같은 이름으로 재설치합니다.

설치 성공, 새 로더 노출, 실제 새 작업이 읽은 경로를 구분해 확인합니다. 설치된 Plugin을 제거할 때는 Codex의 제거 기능으로 설정과 캐시를 함께 정리합니다. Marketplace 항목 삭제만으로 설치본이 제거되지는 않습니다.

`gptplease`는 2026-10-17에 제거했습니다. 과거 상담 패키지와 로그인 프로필은 사용자 데이터로 보존하며 삭제·이관하지 않습니다. [이전 검증 기록](gptplease-transport-validation.md)은 당시 상태를 설명합니다.

Swift Intelligence는 macOS, Command Line Tools를 포함한 Xcode, Python 3가 필요합니다. Xcode에 포함된 `sourcekit-lsp`를 실행하며 외부 MCP 바이너리나 Python 패키지를 설치하지 않습니다. Swift Intelligence 설치 후 Codex를 다시 시작하고 새 작업을 열어 Skill과 MCP 도구를 로드하십시오. 자세한 내용은 [Swift Intelligence 설치 및 사용](../plugins/swift-intelligence/docs/installation-and-usage.md)을 참고하세요.

## Local AI Studio

버전 0.3.0은 별도 `whisper-cli`를 사용하는 [Whisper 전사·추정 타임스탬프 흐름](../plugins/local-ai-studio/skills/local-ai-studio/references/whisper.md)도 제공합니다. 기존 모델 재사용, crop 오프셋, DTW 실패와 정확도 한계를 구분합니다. 별도 CLI 지침이며 네이티브 앱 통합을 뜻하지 않습니다.

`local-ai-studio`는 Local AI Studio를 사용한 이미지·음성·영상·음악·영어→한국어 번역 작업을 수행하는 skills-only Plugin `0.3.0`입니다. Local AI Studio 또는 온디바이스 모델 작업을 요청했는데 LocalAIHub나 필요한 모델 그룹이 없으면 현재 소스를 확인해 로컬에 설치한 뒤 결과를 검증·전달합니다. 일반 미디어 요청만으로 설치를 시작하지 않습니다. 새 작업에서 `$local-ai-studio` 또는 `$local-ai-studio:local-ai-studio`로 호출할 수 있으며 사용자가 선택한 도구·모델·출력 위치·형식을 우선합니다.

아직 푸시하지 않은 checkout을 시험하려면 저장소 루트에서 `codex plugin marketplace add "$PWD"`로 등록한 뒤 `codex plugin add local-ai-studio@oozoofrog-plugin`를 사용하세요. 기존 `oozoofrog-plugin` marketplace가 있으면 source가 원격인지 해당 checkout인지 먼저 확인합니다. Standalone을 선택하면 `plugins/local-ai-studio/skills/local-ai-studio/`를 skill-installer로 설치하되 Plugin과 중복 설치하지 않고 기존 전역 스킬을 임의로 덮어쓰지 않습니다.

Plugin 설치 자체는 LocalAIHub나 모델을 설치하지 않습니다. 스킬을 호출해 로컬 작업을 요청하면 Apple Silicon/macOS와 저장 공간을 확인하고 [LocalAIHub 설치 절차](../plugins/local-ai-studio/skills/local-ai-studio/references/setup.md)로 필요한 소스·앱·모델 그룹을 준비할 수 있습니다. 이미 설치된 경우 `ai --help`, `ai status`, `ai models`와 선택 root/`AIHUB_ROOT`를 확인해 재다운로드를 피합니다. 참조 Mac의 `/Users/oozoofrog/AI/bin/ai`와 `/Users/oozoofrog/AI/LocalAIHub/README.md`는 발견 후보일 뿐 타 기기의 기본 경로가 아닙니다. 모델·생성 미디어·인증·runner·MCP·app·hook을 Plugin에 번들하지 않으며 marketplace `ON_INSTALL`도 모델 라이선스 동의나 인증을 대신하지 않습니다.

Qwen Image 2.1 설치 플래그는 사용자의 명시적 라이선스 동의 후에만 사용합니다. 24 GB Mac에서는 다른 app/UI 작업도 포함해 대형 생성 모델을 직렬로 실행합니다. TTS 출력 디렉터리·전사 stem·그 외 파일 경로의 차이와 `music --prompt`/bare `music`의 동작을 [명령 참고](../plugins/local-ai-studio/skills/local-ai-studio/references/cli-workflows.md)에 정리했습니다.

Plugin 설치 성공, 새 세션에서 읽은 스킬 경로, 모델 readiness, 실제 추론 완료, 결과의 파일·형식·품질 확인은 별도 단계입니다. 배포 검사만으로 실제 생성·재생 품질이나 설치 후 노출을 주장하지 않습니다.

## Interface First Design

`interface-first-design` 0.1.0은 제품 화면·상호작용을 설계·구현·검토하는 skills-only Plugin입니다. 설명문 대신 구조·보이는 조작·상태 피드백으로 사용 흐름을 드러내며, 기능 이름·실제 데이터·사용자 콘텐츠·오류·동의 안내를 보존합니다. 에이전트 답변이나 기술 문서에는 적용하지 않습니다. 별도 런타임·MCP·hooks·인증 정보를 포함하지 않습니다.

원격에 반영된 뒤 다음 명령으로 설치합니다. 기존 marketplace가 있으면 먼저 `codex plugin marketplace upgrade oozoofrog-plugin`로 snapshot을 갱신하세요.

```sh
codex plugin marketplace add oozoofrog/oozoofrog-plugin --ref main
codex plugin add interface-first-design@oozoofrog-plugin
```

게시 전 checkout 검증에는 저장소 루트에서 `codex plugin marketplace add "$PWD"`를 사용하고 source가 그 checkout인지 확인합니다. Standalone 설치는 `plugins/interface-first-design/skills/interface-first-design/`을 skill-installer로 설치하며 기존 설치본을 임의로 덮어쓰거나 Plugin과 중복 설치하지 않습니다.

새 작업에서 `$interface-first-design` 또는 `$interface-first-design:interface-first-design`으로 호출합니다. [스킬](../plugins/interface-first-design/skills/interface-first-design/SKILL.md)과 [가상 예시](../plugins/interface-first-design/skills/interface-first-design/references/examples.md)를 참고하세요. 패키지 검사 통과, 원격 카탈로그 반영, 설치 성공, 새 세션 노출, 실제 제품 UI 동작 검증은 각각 확인해야 합니다.

## fstack

`fstack` 2.0.0은 기존 패키지 ID를 사용합니다. 등록된 우주개구리 마켓플레이스를 갱신한 다음 기존 설치를 업데이트하세요. 신규 설치 명령은 다음과 같습니다.

```sh
claude plugin install fstack@oozoofrog-plugin
codex plugin add fstack@oozoofrog-plugin
```

개발 워크플로는 fstack 하나로 사용할 수 있습니다. 설치 후 한국어로 원하는 결과를 요청하세요. 직접 지정하려면 Claude Code에서는 `/fstack:fstack`, Codex에서는 `$fstack:fstack` 뒤에 요청을 적으세요. 새 세션에서 스킬 목록과 버전을 확인하세요. Cursor에서는 이 저장소의 Cursor 마켓플레이스에 있는 fstack을 선택합니다. 스킬 디렉터리를 직접 읽는 환경에서는 패키지 전체를 보존하고 `plugins/fstack/skills/<이름>`을 스킬 루트에 개별 링크합니다. 이미 별도 pstack이나 같은 이름의 사용자 스킬이 있으면 함께 사용할 수 있습니다. 기존 링크의 소유권을 확인하고 패키지 이름을 지정해 호출하세요.

모델 설정과 워크트리 검사에는 Python 3이 필요합니다. GitHub 감시 도구는 Bun과 gh를 사용합니다. 첫 실행은 잠긴 버전의 의존성을 `FSTACK_CACHE_DIR` 또는 사용자 캐시에 설치합니다. statechart는 지원하는 TypeScript 런타임과 TLC·Java를 사용합니다. Benny는 Cursor Automations를 별도로 구성할 때만 실행합니다. [설치·업데이트·제거 안내](../plugins/fstack/README.md)

## Apple App Design Audit

`apple-app-design-audit` 0.1.0은 Apple 앱 디자인 점검 절차를 담은 skills-only Plugin입니다. 별도 런타임·MCP·hooks·인증 정보·Apple 문서 사본을 포함하지 않습니다. Apple 문서는 설치된 Xcode와 Xcode MCP에서 읽으므로 Xcode가 필요합니다.

```bash
claude plugin install apple-app-design-audit@oozoofrog-plugin
codex plugin add apple-app-design-audit@oozoofrog-plugin
```

새 대화에서 `$apple-app-design-audit` 또는 `$apple-app-design-audit:apple-app-design-audit`으로 호출합니다. 설치·활성화와 새 대화의 스킬 노출은 각각 확인해야 합니다.

## Refactor

`refactor` 0.2.0은 동작 보존 리팩토링과 요청한 SwiftLint 빌드 통합을 수행하는 skills-only Plugin입니다. 통합 시 [빌드 통합 지침](../plugins/refactor/skills/refactor/references/swiftlint-build.md)에 따라 프로젝트 구조에 맞춰 빌드 파일을 수정하고 실제 실행을 검증합니다. 별도 런타임·MCP·hooks를 설치하지 않습니다. Swift 작업은 분석 전용 요청에서도 SwiftLint 진단을 반드시 사용합니다. 도구가 없으면 요청 권한과 저장소·환경 제약에 따라 설치합니다. 진단을 확보하지 못하면 원인과 필요한 조치를 보고하고 작업을 미완료로 남깁니다.

```sh
# marketplace가 없는 경우 먼저 등록합니다.
codex plugin marketplace add oozoofrog/oozoofrog-plugin --ref main
# 기존 marketplace는 snapshot을 갱신합니다.
codex plugin marketplace upgrade oozoofrog-plugin
codex plugin add refactor@oozoofrog-plugin
codex plugin list --marketplace oozoofrog-plugin --json
```

새 대화에서 `$refactor` 또는 `$refactor:refactor`로 호출합니다. 기존 개인 `refactor` 스킬이 있다면 원본을 스킬 검색 경로 밖에 백업하고, Plugin 설치 경로와 내용 일치를 확인한 뒤 개인 사본을 제거합니다. 설치·활성화와 새 대화의 스킬 노출은 별도로 확인합니다. [리뷰와 검증 범위](validation/refactor.md)를 참고하세요.

## Plugin Doctor

`plugin-doctor@oozoofrog-plugin` 0.1.2은 [플러그인 닥터 스킬](../plugins/plugin-doctor/skills/plugin-doctor/SKILL.md)과 표준 라이브러리 Python 스캐너(`scripts/doctor_scan.py`)를 포함하는 skills-only Plugin입니다. 훅과 MCP 서버는 없습니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install plugin-doctor@oozoofrog-plugin
# 또는 Codex
codex plugin add plugin-doctor@oozoofrog-plugin
```

새 대화에서 `$plugin-doctor`로 호출해 대상 저장소의 토큰 진단(읽기 전용)이나 자가 개선(전후 스냅샷 비교 포함)을 실행합니다.

## Agent Context Audit

`agent-context-audit@oozoofrog-plugin` 0.1.0은 [에이전트 컨텍스트 감사 스킬](../plugins/agent-context-audit/skills/agent-context-audit/SKILL.md), 표준 라이브러리 Python 도우미 2종(`scripts/inventory.py`, `scripts/ablation_kit.py`), [블라인드 애블레이션 프로토콜](../plugins/agent-context-audit/skills/agent-context-audit/references/ablation-protocol.md), 라우팅 eval(`evals/`)을 포함하는 skills-only Plugin입니다. 훅과 MCP 서버는 없습니다. Claude Code, Codex, Gemini CLI·Antigravity 공용으로 쓸 수 있습니다.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install agent-context-audit@oozoofrog-plugin
# 또는 Codex
codex plugin add agent-context-audit@oozoofrog-plugin
```

Gemini CLI·Antigravity처럼 스킬 디렉터리를 직접 읽는 환경에서는 `plugins/agent-context-audit/skills/agent-context-audit/`를 스킬 검색 경로에 연결해 사용합니다. 기본 진입은 읽기 전용 인벤토리·분류(Phase 1)이며, 산문 삭제(Gate 1)와 A/B/C 애블레이션 실행(Gate 2)은 승인 후 진행합니다.

## 별도 Mac 자동화 프로젝트

Mac·iOS 시뮬레이터 자동화는 [Mac Pilot](https://github.com/oozoofrog/mac-pilot)에서 설치·개발·배포합니다. 기존 Keychain·프로필·캡처와 사용자 설정은 유지합니다.
