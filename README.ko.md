# oozoofrog-plugin

[리팩토링](plugins/refactor/skills/refactor/SKILL.md) 0.2.0은 동작을 보존하면서 책임·의존 관계·코드 냄새를 정리하는 skills-only Plugin입니다. SwiftLint 빌드 통합 요청도 수행합니다. Xcode·SwiftPM 구조에 맞춰 연결하고 중복 실행·설정·오류 전파를 실제 빌드로 검증합니다. 관련 없는 기능 추가, 버그 수정, 포맷 변경만을 위한 요청에는 적용하지 않습니다. 기존 변경과 저장소 검증 규칙을 보존하며 범위가 불명확할 때만 조사 후 질문합니다. Swift 작업은 분석 전용 요청도 SwiftLint 진단을 필수로 사용합니다. 유효한 진단을 확보하지 못하면 완료로 보고하지 않습니다. 설치는 현재 요청과 저장소·환경 권한을 따릅니다. [설치](docs/plugin-installation.md#refactor) 후 새 대화에서 `$refactor` 또는 `$refactor:refactor`를 사용합니다. [리뷰와 검증 범위](docs/validation/refactor.md)를 확인하세요.

[WinPilot](plugins/winpilot/skills/winpilot/SKILL.md) 0.5.1은 기존 Windows Pilot 제어기를 이 저장소로 이관합니다. `$winpilot` 또는 `windows-pilot` 요청으로 Windows 앱·게임을 WGC·UIA로 관찰하고 화면 안내·중지 기능이 있는 전경 입력을 수행합니다. Windows x64 Plugin은 MCP 설정을 포함하고 첫 연결에서 해시를 검증한 독립 실행형 런타임을 설치합니다. 기존 실행 파일명과 도구명은 유지합니다. [설치](docs/plugin-installation.md#winpilot)와 [검증 범위](docs/validation/winpilot.md)를 확인하세요.

[English](README.md) | 한국어

[High Council Implementation](plugins/high-council-implementation/skills/high-council-implementation/SKILL.md)은 고등 모델 하나 또는 여럿(council)에게 구현 프롬프트를 작성·검토하게 하려는 명시적 요청에 사용합니다. 작성 모델과 검토 모델은 특정 제공자에 고정하지 않고, 지금 호스트 도구가 실제로 받는 고등 모델 중에서 고릅니다. 쓸 수 없는 모델은 다른 모델로 바꾸지 않고 알립니다. 에이전트에게 주는 지시는 사용자가 한국어로 요청했더라도 영어로 옮겨 전달하고, 사용자에게 하는 답은 사용자의 언어로 합니다. 전체 프롬프트를 검토한 뒤 사용자가 구현 모델과 새 세션 시작 여부를 선택합니다. 일반 구현 요청에는 적용하지 않습니다. [작업 절차](plugins/high-council-implementation/skills/high-council-implementation/references/workflow.md)를 확인하세요.

[Interface First Design](plugins/interface-first-design/skills/interface-first-design/SKILL.md) (`interface-first-design` 0.1.0)은 제품 UI를 설계·구현·검토할 때 사용합니다. 설명문이 화면 구조·보이는 조작·상태 피드백을 대신하는 경우에 특히 유용합니다. 기능 이름·사용자 콘텐츠·실제 데이터·오류·동의 안내는 보존합니다. 에이전트의 답변이나 기술 문서에는 적용하지 않습니다. 런타임이나 hooks가 없는 skills-only Plugin이며, 배포 검사와 행동 평가·실제 UI 검증은 구분합니다. [설치 안내](docs/plugin-installation.md#interface-first-design)를 참고하세요. [검증 결과와 한계](docs/validation/interface-first-design.md).

호출 예: `$interface-first-design으로 이 제품 UI의 구조·조작·상태를 설계하거나 검토해 주세요. 필요한 문구와 데이터의 의미는 유지해 주세요.`

[한국어 개발 문서](plugins/korean-tech-writing/skills/korean-tech-writing/SKILL.md) (`korean-tech-writing` 0.1.0)는 spec, ADR, README, runbook, 규칙 문서, 커밋 메시지, PR 설명과 리뷰 코멘트를 씁니다. 요구 강도는 RFC 2119·RFC 8174를 따르고, 허용(MAY)은 "…해도 된다"로 씁니다. 문장은 ASD-STE100 원칙을 한국어에 맞게 적용하고, 사실과 확인 수준을 원문대로 유지합니다. 같은 Plugin의 [PR 제안 리뷰](plugins/korean-tech-writing/skills/pr-suggest/SKILL.md)(`pr-suggest`)는 남의 PR 개선안을 suggestion 묶음 리뷰 1건으로 올립니다. 올리기 전에 `suggest.py`가 suggestion을 PR head 원본에 다시 적용해, 결과가 수정본과 같은지 확인합니다. [설치 안내](docs/plugin-installation.md#korean-tech-writing)를 참고하세요.

[한국어 제품 글쓰기](plugins/korean-product-writing/skills/korean-product-writing/SKILL.md)는 사실·조건·요청한 구성요소를 보존하며 제품 문구를 다듬습니다. skills-only Plugin에는 런타임이나 hooks가 없습니다. 앞선 실패 뒤 같은 6개 입력의 회귀 검사를 통과했으며 [이력과 한계](drafts/korean-product-writing/tests/regression-v4/results.md)를 보존합니다. 설치와 자동 로딩은 시험하지 않았습니다.

설치 후 호출 예: `$korean-product-writing로 이 화면의 제목·설명·버튼을 사실과 조건을 유지해 다듬어 주세요.` 실제 설치나 자동 호출을 시험했다는 뜻은 아닙니다.

`auto-flow`와 `guided-execution`은 폐기했습니다. 여러 단계의 계획·분담·검증 작업에는 [graph-flow](https://github.com/oozoofrog/graph-flow)를 사용하세요. 기존 설치본은 호스트의 Plugin 제거 기능으로 정리하며, Codex에서는 설정과 캐시를 함께 정리합니다. Marketplace 항목 삭제만으로 설치본이 제거되지는 않습니다. [제거 안내](docs/plugin-installation.md#retired-plugins)를 참고하세요.

## Jev Client

[jev-client](plugins/jev-client/skills/jev-client/SKILL.md)는 Swift로 만든 `jev-client` 명령으로 TypeSafe Jev(System One API)에 참/거짓·선택·점수 질문을 보내고, TypeSafe와 OpenAI API 키를 macOS 키체인에 저장합니다. 명령은 `tools/jev-client/Scripts/install.sh`로 빌드해 `~/.local/bin`에 설치합니다.

## OpenAI Decisions

[openai-decisions](plugins/openai-decisions/skills/openai-decisions/SKILL.md)는 텍스트·JSON·이미지의 분류, 참/거짓 확률, 기준표 점수를 OpenAI Decisions API로 구합니다. 기존 MCP/Pi 도구 또는 공통 CLI를 사용하며, 도구가 없을 때는 공식 OpenAI CLI 직접 호출 절차를 제공합니다. skills-only Plugin 설치와 도구 등록·키 보관·API 과금 설정은 별개입니다. [설치와 실행 조건](docs/plugin-installation.md#openai-decisions)을 확인하세요.

## Local AI Studio

`$local-ai-studio`는 Apple Silicon Mac에서 Local AI Studio의 `ai` CLI로 이미지 생성·편집, 음성 합성·전사, 영상·음악 생성, 영어→한국어 번역을 실행하고 결과물을 검증·전달합니다. Local AI Studio 또는 온디바이스 모델 작업을 요청했는데 LocalAIHub나 필요한 모델이 없으면 해당 소스와 요청에 필요한 모델 그룹만 로컬에 설치한 뒤 작업을 이어갑니다. 일반 미디어 요청만으로 대용량 설치를 시작하지 않으며, 사용자가 지정한 도구·모델·저장 위치·형식을 우선합니다.

```text
$local-ai-studio로 이 녹음을 전사해 지정한 폴더에 SRT로 저장하고 결과를 확인해주세요.
$local-ai-studio로 기존 로컬 Whisper 모델을 재사용해 녹음을 전사하고, 추정 타임스탬프와 검토 상태를 알려주세요.
$local-ai-studio로 비상업적 평가용 찻주전자 이미지를 만들고 PNG 파일을 확인해주세요.
$local-ai-studio로 이 영어 문서를 한국어로 번역해 지정한 TXT 파일로 저장해주세요.
```

skills-only Plugin `0.3.0`을 제공합니다. Plugin에 모델·런타임·생성 미디어·인증·실행기 바이너리는 포함하지 않습니다. 설치 시 현재 소스·CLI 기능, 선택한 저장 위치와 용량을 확인하고 필요한 모델만 받습니다. `/Users/oozoofrog/AI`는 참조 Mac의 발견 후보일 뿐 보편적인 기본값이 아닙니다. Qwen Image 다운로드에는 사용자의 명시적 라이선스 동의가 필요합니다. 24 GB Mac에서는 대형 생성 모델을 한 번에 하나만 실행합니다.

버전 0.3.0에는 별도 `whisper-cli`를 사용하는 로컬 Whisper 음성 인식·전사·추정 타임스탬프 흐름도 있습니다. 검증된 모델은 이동하거나 기본 재다운로드하지 않고 재사용합니다. 이 흐름은 LocalAIHub 설치가 필요하지 않으며, 네이티브 앱의 Whisper 지원을 뜻하지 않습니다. DTW 토큰 시점은 실험적 정렬 추정값입니다. 실제 노래 시작·끝의 검증이나 기존 자막 교체 근거로 단정하지 않습니다. [Whisper 참고](plugins/local-ai-studio/skills/local-ai-studio/references/whisper.md)를 확인하세요.

설치 후 선택한 실행기의 `ai --help` 또는 `whisper-cli --help`로 지원 명령을 확인합니다. 공개 LocalAIHub 소스와 다른 로컬 체크아웃의 기능이 다를 수 있습니다. `READY`·종료 코드·`Output:` 로그만으로 결과 품질을 주장하지 않으며 실제 파일·형식·미리보기/재생/내용 확인 여부를 구분해 전달합니다. [스킬 본문](plugins/local-ai-studio/skills/local-ai-studio/SKILL.md), [LocalAIHub 설치](plugins/local-ai-studio/skills/local-ai-studio/references/setup.md), [명령·출력 규칙](plugins/local-ai-studio/skills/local-ai-studio/references/cli-workflows.md), [Plugin 설치 안내](docs/plugin-installation.md#local-ai-studio)를 참고하세요.

## Swift Intelligence

`swift-intelligence`는 Xcode의 SourceKit-LSP로 Swift 정의, 참조, 구현, 타입, 심볼 및 진단을 읽기 전용으로 조회합니다. MCP 서버가 필요한 Plugin이므로 `plugins/swift-intelligence/`에만 제공합니다. Python 3 외의 Python 패키지나 외부 MCP 바이너리를 추가로 설치하지 않습니다.

## 과거 검증 기록

제거된 스킬의 배포·실행 검증은 당시 기록으로 보존합니다. [GPT Please 검증 기록](docs/gptplease-transport-validation.md)도 현재 제공 기능이 아닙니다. [모델 정책 검토](docs/model-routing-review.md)와 [검증 기록](docs/model-routing-validation.md)은 현재 제공 기능과 구분해서 읽으세요. `scripts/model_routing_eval.py`는 기존 합성·관측 기록을 검사하는 오프라인 도구입니다.

## 인계 문서

[인계 문서](plugins/handoff/skills/handoff/SKILL.md) (`handoff` 0.1.2)는 작업 상태를 프로젝트 안의 `_context/handoff/<브랜치>.md`에 남겨, Claude Code에서 `/clear`나 새 세션 뒤에도 압축에 기대지 않고 이어가게 합니다. `_context/`는 기본으로 Git에 올라가지 않습니다. Claude Code에서는 훅 3개가 함께 등록됩니다: `/clear` 뒤에는 인계 문서 전체를, 새로 시작할 때는 문서 위치와 목표만 넣고, 재개(resume)·fork와 T3 Code 위임 스레드에는 아무것도 넣지 않으며, 압축 요약을 `_context/sessions/`에 보관합니다. 어떤 훅도 인계를 쓰라고 작업을 멈추지 않습니다. 인계 문서는 사용자가 원할 때 씁니다. 14일 넘게 갱신되지 않았거나 커밋이 30개 넘게 지났거나 기록이 갈라졌거나 압축 전에 쓴 문서는 넣지 않고 위치만 알립니다. 끝난 문서와 사라진 브랜치의 문서는 보관 폴더로 옮기고, 오래된 보관본은 지웁니다. Python 3과 Git이 필요하며 MCP 서버는 없습니다. Codex에서는 스킬만 쓸 수 있습니다. [설치](docs/plugin-installation.md#handoff)를 확인하세요.

## 모델 선택

[모델 선택](plugins/model-advisor/skills/model-advisor/SKILL.md) (`model-advisor` 0.1.1)은 작업에 맞는 Claude 모델(Haiku 5.5, Sonnet 5.5, Opus 5.5, Fable 5.2)과 effort를 추천합니다. 넘겨 달라고 하면 이 대화 없이도 시작할 수 있는 지시문을 써서, 그 모델·effort로 서브에이전트를 부르거나 `claude --bg`로 백그라운드 Claude Code 세션을 띄웁니다. 띄운 뒤 `claude logs`에서 실제 모델을 확인하고 `claude attach <id>`로 여는 방법을 알려 줍니다. 현재 세션의 모델은 바꾸지 못하므로 `/compact`, `/model`, `/effort` 순서를 안내합니다. 백그라운드 세션은 `claude` CLI와 신뢰 승인을 마친 프로젝트 폴더가 필요합니다. 모델별 기준과 가격은 2026-11-09 claude.dev 글을 따릅니다. Codex에서는 스킬만 쓸 수 있습니다. [설치](docs/plugin-installation.md#model-advisor)를 확인하세요.

## 모델 적합성 검토

[모델 적합성 검토](plugins/model-fit-review/skills/model-fit-review/SKILL.md) (`model-fit-review` 0.1.0)는 지난 Claude Code 세션을 돌아보며 어떤 작업에 Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5와 어떤 effort가 맞았는지 감각을 기르게 돕습니다. 실제 작업 단위로 사례 카드를 만들고, 먼저 고른 뒤 답을 보는 연습을 두 번 하며, 원하면 몇 건을 다른 회사 모델이 블라인드로 판정하는 재실행으로 확인합니다. 비용 감사가 아니므로 창작이나 깊은 분석 작업을 토큰 절약만을 이유로 낮추지 않습니다. 세션 로그(`~/.claude/projects`)만으로 동작하고, T3 Code 상태 DB가 있으면 읽기 전용 사본에서 사람이 직접 보낸 메시지, 실행 완료 시각, 다른 에이전트가 시작한 실행을 더합니다. 모델과 토큰 사용량은 로그에 있고, effort도 대부분의 로그 항목에 기록됩니다. 분류용 서브에이전트에 메시지 본문을 보내기 전에 동의를 받습니다(C0). 재실행(G1)과 CLAUDE.md·메모리·설정·훅 변경(G2)은 승인을 받은 뒤에만 진행합니다. 결과 파일과 DB 사본 위치는 실행할 때 직접 고릅니다. [설치](docs/plugin-installation.md#model-fit-review)를 확인하세요.

## fstack

[한국어 용도별 명령과 이전 이름](plugins/fstack/commands.ko.md)

개발 워크플로에는 fstack 하나를 설치하세요. Codex에서 직접 지정할 때는 `$fstack:fstack`, Claude Code에서는 `/fstack:fstack` 하나만 기억하면 됩니다. “두 방식 중 우리 앱에 맞는 쪽을 실제로 비교해줘” 또는 “이 변경이 다른 기능에 영향을 주는지 확인해줘”처럼 원하는 결과를 말하면 fstack이 필요한 절차를 고릅니다. 코드 설명, 요청문 다듬기, 상태 전이 검증, 병렬 검토도 같은 방식으로 요청할 수 있습니다. [사용법](plugins/fstack/README.md)

## 프로젝트 위키

[프로젝트 위키](plugins/project-wiki/skills/project-wiki/SKILL.md) (`project-wiki` 0.1.0)는 프로젝트마다 `_context/wiki`에 Obsidian 위키를 만들어, 요청 하나가 끝날 때마다 작업 기록(요청 원문, 결과, 지시 쪽 회고, 대응 쪽 회고)을 남기고, 되풀이된 교정을 교훈으로 모읍니다. 교훈은 후보 → 채택 → 규칙화 → 폐기 순서로 바뀌며, 적용 기록과 숫자는 에이전트가 고치고 상태는 사용자가 회고나 fstack capture-lessons에서 고릅니다. 훅은 쓰지 않습니다. 의미 있는 작업은 에이전트가 바로 기록하고, 나머지는 "위키에 남길까요?"라고 한 줄로 묻습니다. 이전 Claude Code 대화(git·T3 worktree와 예전 프로젝트 경로 포함), Codex 세션, 인계 문서, 에이전트 메모리, git 기록에서 위키를 채우고, 기록원마다 읽은 위치를 남겨 다음에는 새 내용만 읽습니다. 검사 스크립트는 속성 형식, 끊긴 링크와 별칭 링크, 대시보드 보기 이름, 교훈 숫자, 근거 경로, 개인 정보를 확인합니다. 사용자가 고친 기본 파일은 다시 실행해도 덮어쓰지 않습니다. Python 3이 필요하고, 위키를 볼 때만 Obsidian이 필요합니다. 기본 템플릿은 한국어입니다. [설치](docs/plugin-installation.md#project-wiki)를 확인하세요.

## 기술 블로그 글쓰기

[기술 블로그 글쓰기](plugins/tech-blog-writing/skills/tech-blog-writing/SKILL.md) (`tech-blog-writing` 0.1.1)는 릴리스 노트, 커밋, 측정값, 에이전트 세션 기록으로 한국어·영어 기술 블로그 글을 씁니다. 먼저 수치마다 출처와 확인 수준을 적은 근거 목록을 만들고, 주장 하나와 반전 지점, 한계 절을 갖춰 쓴 뒤 언어별로 한 번씩 다듬습니다. 두 언어로 쓸 때는 첫 글을 문장 단위로 옮기지 않고 근거 목록과 개요에서 둘째 글을 따로 씁니다. `check_parity.py`(Python 3, 표준 라이브러리)는 두 파일의 본문 숫자, 표 행별 숫자, 코드 블록, 인라인 코드, 링크 대상, `##` 제목 수를 비교합니다. 어느 숫자가 어느 주장에 속하는지는 알 수 없어서 두 글을 직접 읽어야 합니다. 공개된 Mac Pilot 1.9.0 릴리스로 만든 예제(근거 목록과 이 검사를 통과하는 한국어·영어 초안)가 들어 있습니다. 글을 게시하거나 커밋·푸시하지 않으며, 로컬 경로·계정 이름·비공개 세션 원문은 글에 넣지 않습니다. [설치](docs/plugin-installation.md#tech-blog-writing)와 [예제](plugins/tech-blog-writing/skills/tech-blog-writing/references/example.md)를 확인하세요.

## App Store 리뷰 요청

[Review Moment](plugins/review-moment/skills/review-moment/SKILL.md)는 iPhone·Mac 앱에서 사용자가 핵심 작업을 마치는 지점을 찾고 StoreKit 별점·리뷰 요청을 구현합니다.

## Apple 앱 디자인 점검

[Apple 앱 디자인 점검](plugins/apple-app-design-audit/skills/apple-app-design-audit/SKILL.md) (`apple-app-design-audit` 0.1.0)은 macOS·iOS·iPadOS용 SwiftUI·AppKit 앱의 디자인을 Apple HIG와 Liquid Glass 기준으로 점검하고 고칩니다. 실제 앱을 실행해 화면 모양·접근성 설정·창 크기·콘텐츠 상태별 캡처를 모으고, 결함마다 원인 코드와 근거 문서를 붙여 보고합니다. Apple 문서는 Xcode MCP `DocumentationSearch`와 Xcode에 들어 있는 파일에서 읽으며, 사본을 포함하지 않습니다. 웹 UI, 크로스플랫폼 프레임워크, App Store 스크린샷, 문구만 고치는 작업에는 쓰지 않습니다. 지침만 담은 skills-only Plugin입니다. [설치](docs/plugin-installation.md#apple-app-design-audit)와 [검증 범위](docs/validation/apple-app-design-audit.md)를 참고하세요.

## 야생 학습 독서 코치 만들기

[야생 학습 독서 코치 만들기](plugins/wild-reading-coach-builder/skills/wild-reading-coach-builder/SKILL.md)는 책의 PDF, EPUB, Markdown, 텍스트 또는 발췌문으로 개인 독서 코치를 만듭니다. 코치는 판본별 색인과 본문을 근거로 읽을 곳을 추천하고, 독자가 실제로 읽은 범위를 별도로 기록합니다. 독자가 요청하면 로컬 실험 페이지를 만들어, 독자가 쓴 예측과 나중에 보고한 결과를 나란히 보여 줍니다.

## Hillclimb Orchestrator

[Hillclimb Orchestrator](plugins/hillclimb-orchestrator/skills/hillclimb-orchestrator/SKILL.md) (`hillclimb-orchestrator` 0.1.0)는 읽기 쉬운 오케스트레이터가 사용자와 직접 소통하면서 Codex(`gpt-6.2-astra`), Claude Fable(`claude-fable-5-2`), Antigravity 워커를 격리된 워크트리에서 지휘하는 skills-only Plugin입니다. 정량 지표·벤치마크·지연 시간을 끌어올리는 **Mode A(Hillclimb)**와 기능 구현·심층 디버깅·리팩토링·병렬 분담·교차 모델 검토를 다루는 **Mode B(General Orchestration)**를 지원합니다. 표준 라이브러리만 쓰는 읽기 전용 Python 3 스크립트(`scripts/check-hillclimb-quota.py`)로 자격증명을 읽지 않고 `orca account list --json`과 Antigravity quota-mirror 여유량을 확인하며, [프롬프트·명령 템플릿](plugins/hillclimb-orchestrator/skills/hillclimb-orchestrator/references/prompt-templates.md)에 Orca 실행법과 비-Orca CLI 대안을 함께 담았습니다. 훅과 MCP 서버는 없습니다. [설치](docs/plugin-installation.md#hillclimb-orchestrator)를 확인하세요.

## 플러그인 닥터

[플러그인 닥터](plugins/plugin-doctor/skills/plugin-doctor/SKILL.md) (`plugin-doctor` 0.1.2)는 MCP 서버, CLI, 에이전트 스킬의 LLM 토큰 사용량을 진단하고 안전 규칙·테스트 계약을 깨지 않고 자가 개선할 수 있게 돕습니다. 표준 라이브러리 Python 스캐너(`scripts/doctor_scan.py`)가 `SKILL.md`·`references/` 로드 예산, 모놀리식 문서, 끊긴 로컬 링크, pretty-printed JSON, `structuredContent` 중복 출력, Retina/PNG 스크린샷 냄새, 선택적 라이브 MCP `tools/list` 스키마를 측정하고 전후 스냅샷 비교표를 출력합니다. [설치](docs/plugin-installation.md#plugin-doctor)를 확인하세요.

## 에이전트 컨텍스트 감사

[에이전트 컨텍스트 감사](plugins/agent-context-audit/skills/agent-context-audit/SKILL.md) (`agent-context-audit` 0.1.0)는 저장소의 비정형 에이전트 문서(`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTEXT.md`, 스킬, Cursor·에이전트 규칙, 아키텍처·명세 문서)를 감사해 기계적으로 강제할 수 있는 규칙은 코드·타입·린트·테스트로 먼저 치환하고, 남은 문서는 사전 등록 프룬 규칙과 블라인드 A/B/C 애블레이션으로 컨텍스트 창을 차지할 자격을 검증합니다. 표준 라이브러리 Python 도우미 2종(`scripts/inventory.py`, `scripts/ablation_kit.py`), [블라인드 애블레이션 프로토콜](plugins/agent-context-audit/skills/agent-context-audit/references/ablation-protocol.md), 라우팅 eval(`evals/`)을 포함하며, 규칙을 유지한 채 토큰 포맷만 압축할 때는 `plugin-doctor`를 사용합니다. [설치](docs/plugin-installation.md#agent-context-audit)를 확인하세요.

## 개발자 SNS 홍보·런칭

[개발자 SNS 홍보·런칭](plugins/dev-sns-launch/skills/dev-sns-launch/SKILL.md) (`dev-sns-launch` 0.1.0)는 개발 도구·앱·오픈소스의 X, Hacker News(Show HN), GeekNews(Show GN), Reddit, Product Hunt 홍보와 댓글 응대를 실전 가드레일과 함께 처리합니다. 개인 계정·자산·서브레딧 규칙·JSONL 캠페인 원장은 공개 플러그인 밖의 로컬 프로필(`~/.config/dev-sns-launch/profile.json`)로 분리하고, 표준 라이브러리 Python 린터(`scripts/sns_guard.py`)로 쿨다운·9:1 비율·서브레딧 워밍업/요일 제한·X 가중 글자 수·Show HN formatdoc·한영 AI 슬롭·사실 버전/가격 드리프트·명시적 초안 승인·게시 후 `[dead]`/`[removed]` 및 X 스팸 답글 펼침 여부를 기계적으로 검증합니다. [설치](docs/plugin-installation.md#dev-sns-launch)를 확인하세요.

## Unslop

[Unslop](plugins/unslop/skills/unslop/SKILL.md) (`unslop` 0.2.0)은 23개 로캘(스위스 독일어 `de-CH` 포함 24개 표준 태그)의 텍스트·문서·PR·답장에서 AI 및 에이전트 슬롭을 3단 계층으로 검사·린트·교정합니다. 표준 라이브러리만 쓰는 Python 3 린터(`scripts/unslop_lint.py`)는 코드 펜스·인라인 코드·URL·PR 인용 블록(`>`, `<details>`)을 마스킹한 뒤 1단(챗봇 잔재·아첨 도입·자기 설명적 메타 정보[작성/수정 안내, 읽는 시간·대상 독자·SEO 배너, 요약·진행 중계 라벨, 편집 플레이스홀더]·이모지/굵은 콜론 불릿·에이전트 트레일러·비영어 PR의 영어 헤딩 누수·diff 대비 비대화·기대 언어 덮어쓰기), 2단(로캘×매체 문장부호·`zh-TW` 대륙 용어·`fa` 반공백 ZWNJ 탈락·`fr` 문장부호 공백·`de`/`de-CH` 대시와 `ß`·`ar` 라틴 문장부호·`pt-BR`/`pt-PT` 일관성), 3단(공존·밀도 기반 구문/LexA 클러스터)을 순서대로 점검하며, 단일 격식어만으로 비원어민 문장을 오탐하지 않습니다. 한국어 개발 문서 작성(`korean-tech-writing`), UI 문구(`korean-product-writing`), 기술 블로그(`tech-blog-writing`), SNS 홍보(`dev-sns-launch`), 에이전트 규칙 감사(`agent-context-audit`)와 역할을 분리합니다. [설치 안내](docs/plugin-installation.md#unslop)를 확인하세요.

## UX 동선 점검

[UX 동선 점검](plugins/ux-flow-audit/skills/ux-flow-audit/SKILL.md) (`ux-flow-audit` 0.1.0)은 기존 제품의 실제 동선(웹·네이티브 앱·CLI)을 따라가며 사용자가 체감하는 UX 마찰을 3~6개 문제 주제로 추출하고, 사용자의 명시적 동의(`approve` / `re-scope` / `defer` / `reject`)를 받은 항목만 변경한 뒤 동일 동선을 전/후 재검증하는 skills-only Plugin입니다. 1단계(동선 탐색~동의 게이트)에서는 제품 소스를 수정하지 않으며, 모든 관찰을 `observed-live` / `code-inferred` / `unreached` 근거 등급으로 분리합니다. Apple HIG·Liquid Glass 점검(`apple-app-design-audit`), 단일 화면 구조·조작 설계(`interface-first-design`), 한국어 문구 전용 교정(`korean-product-writing`), 초기 디자인 시스템 설계(`design-workbench`), 일반 코드 검토·리팩토링(`fstack`·`refactor`)과 역할을 분리합니다. [설치 안내](docs/plugin-installation.md#ux-flow-audit)를 확인하세요.

## 설치

필요한 Plugin만 선택해 설치합니다. 아래 명령은 해당 변경이 원격 marketplace에 반영된 뒤 사용할 수 있습니다.

```bash
codex plugin marketplace add oozoofrog/oozoofrog-plugin --ref main
codex plugin add swift-intelligence@oozoofrog-plugin
codex plugin add local-ai-studio@oozoofrog-plugin
```

Claude Code에서는 같은 저장소의 Claude marketplace를 등록하고 같은 `<plugin>@oozoofrog-plugin` 선택자로 설치합니다.

```bash
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install swift-intelligence@oozoofrog-plugin
claude plugin marketplace update oozoofrog-plugin
```

Claude Code에서는 스킬이 설명에 따라 로드되거나 `/<plugin>:<skill>`로 호출됩니다. `$<skill>` 호출은 Codex 문법입니다.

다른 Plugin의 요구 사항과 standalone 설치는 [Plugin 설치 안내](docs/plugin-installation.md)를 참고하세요.

## 검증

버전 변경·검증한 커밋·GitHub 게시·선택 설치는 [Plugin 배포 절차](docs/plugin-release.md)를 사용합니다.

```bash
python3 -m unittest discover -s scripts/tests -v
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py plugins/local-ai-studio/skills/local-ai-studio
git diff --check
```

Plugin manifest와 marketplace는 저장소 배포 검사로 확인합니다. 실제 원격 등록·설치는 별도 `CODEX_HOME`에서 CLI로 검증하며 기존 설치·인증을 변경하지 않습니다. Swift Intelligence를 수정할 때는 해당 Plugin의 검증 지침을 별도로 따릅니다. 변경 기록은 [CHANGELOG.md](CHANGELOG.md)에 있습니다.

## C4fy

[C4fy](plugins/c4fy/skills/c4fy/SKILL.md)는 소스 근거를 갖춘 C4 시스템 맥락·컨테이너·컴포넌트·코드 구조도를 독립 HTML로 만듭니다. 둥근 카드와 부드러운 색상을 사용하며 C1/C2/C3/C4를 확대 전환합니다. 도메인·유형·역할을 자동 분류해 색상·도형·아이콘에 적용합니다. 추론 근거와 명시적 재정의를 보존하며 노드·소스 상세, SVG·JSON 저장을 지원합니다. 일반 흐름도와 시퀀스 다이어그램은 대상이 아닙니다.

`$c4fy`로 프로젝트의 C1·C2·C3·C4 구조를 요청할 수 있습니다. C4는 컴포넌트 내부의 코드 구조를 설명할 때 선택적으로 추가합니다. 소스 근거가 있는 클래스·인터페이스·함수 등의 관계를 표시하며, 코드 데이터가 없는 기존 C1·C2·C3 모델도 그대로 사용할 수 있습니다. Archify의 제작·검증 흐름만 참고한 독립 구현이며 Archify 설치나 코드에 의존하지 않습니다. 생성에는 Node.js 18 이상이 필요하고 결과 HTML은 오프라인에서 작동합니다. ‘동작 줄이기’를 켜면 즉시 전환합니다. [모델 계약](plugins/c4fy/skills/c4fy/references/model.md)에 계층·근거·출력 범위를 정리했습니다. 이 마켓플레이스를 등록한 뒤 `codex plugin add c4fy@oozoofrog-plugin`으로 설치합니다.

## 별도 Mac 자동화 프로젝트

Mac·iOS 시뮬레이터 자동화는 [Mac Pilot](https://github.com/oozoofrog/mac-pilot)에서 설치·개발·배포합니다. 기존 Keychain·프로필·캡처와 사용자 설정은 유지합니다.
