<p align="center"><img src="assets/hero.ko.png" alt="렌더를 큐에 넣고 QA가 겹침을 찾게 하세요. 의도한 겹침 1개 중 1개 발견, 오탐 0." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-338ced?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/tests-4_passing-00a888?style=flat-square" alt="4 tests passing">
  <img src="https://img.shields.io/badge/Blender-5.2.4_tested-e76624?style=flat-square" alt="Blender 5.2.4 tested">
  <img src="https://img.shields.io/badge/MCP-stdio-d28e05?style=flat-square" alt="MCP stdio">
</p>

<h1 align="center">🎬 의도한 겹침 1개를 1개 모두 찾고, 오탐은 0개.<br>큐로 24프레임을 18초에 렌더했어요.</h1>

<h3 align="center">코딩 에이전트가 MCP로 조종하는 Blender 렌더 큐 + QA 도구예요. 렌더를 넣고, 진행을 보고, 겹침 리포트와 컨택트 시트를 확인하되, 무엇도 삭제할 수 없어요.<br>Blender 5.2.4와 작은 데모 장면으로 처음부터 끝까지 실측했어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🧯 1 / 1</h2><b>심어 둔 겹침을 찾았고 다른 건 없어요</b><br><sub>Pillar x Ball, 프레임 19·25·31 · 물체 3개, 샘플 프레임 9개</sub></td>
<td align="center" width="33%"><h2>⏱️ 0.34-0.41초</h2><b>프레임당(시작 시간 제외)</b><br><sub>Blender 시작 포함 0.76초 · 480x270, 샘플 16</sub></td>
<td align="center" width="33%"><h2>🖼️ 약 50ms</h2><b>프레임 8장 컨택트 시트당</b><br><sub>MCP <code>contact_sheet</code> 호출 전체 시간</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="실제 실행의 컨택트 시트 3장과 QA 리포트" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="MCP로 작업 4개를 넣고 워커가 렌더, QA가 겹침을 보고해요" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="전후 비교" width="100%"></p>

왼쪽은 큐가 내놓은 그대로의 결과로, 폴더 3개에 흩어진 프레임이에요. 오른쪽은 샷 하나의 `contact_sheet`와 일부러 만든 겹침을 알려 주는 `qa_summary` 결과예요. 둘 다 실제 실행에서 나왔고 `BRQ_BLENDER=<blender> python analysis/before_after.py`로 만들어요.

## 🤔 왜 만들었나요

에이전트에게 렌더를 맡기면 세 가지가 자주 틀어져요. 같은 샷을 두 번 넣고, 지금 뭐가 돌아가는지 잊고, Blender를 열지 않고는 두 물체가 겹쳤는지 말해 주지 못해요. 이 서버는 텍스트 파일 큐, 워커, 메시 겹침 검사기, 컨택트 시트를 주고 가장 위험한 동작 하나를 없앴어요. 삭제 도구가 없고, 모든 경로는 프로젝트 폴더 안에 있어야 해요.

| 도구 | 하는 일 |
|---|---|
| `queue_view` / `queue_add` / `queue_hold` | 작업 보기·추가·보류(줄은 옮길 뿐 지우지 않아요) |
| `render_status` | 지금 도는 작업과 최신 프레임 |
| `qa_summary` | 최신 겹침 리포트를 숫자 위주로 요약 |
| `contact_sheet` | 프레임 폴더나 영상에서 PNG 격자 한 장 |
| `previews_today` | 오늘 만든 미리보기 영상 목록 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="python analysis/demo.py: 큐, 렌더, QA, 컨택트 시트의 실제 출력" width="88%"></p>

```
pip install blender-render-queue-mcp      # 또는: pip install -e .
```

Claude Code:

```
claude mcp add brq -e BRQ_PROJECT_DIR=/path/to/project -- brq-mcp
```

Claude Desktop(`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "brq": {
      "command": "brq-mcp",
      "env": { "BRQ_PROJECT_DIR": "/path/to/project" }
    }
  }
}
```

| 변수 | 뜻 |
|---|---|
| `BRQ_PROJECT_DIR` | 필수. `.blend` 파일과 결과물이 있는 루트 폴더예요. 서버가 읽고 쓰는 모든 것이 이 안에 있어야 해요. |
| `BRQ_QUEUE_DIR` | 선택. `queue.txt`, `hold.txt`, `done.txt`, `running.json`을 둘 곳이에요. 기본값은 `<project>/.brq`예요. |

## 📊 결과

2026-12-13에 실제로 끝까지 돌린 결과예요. Windows 11, 논리 CPU 32개, Blender 5.2.4 LTS, 모두 낮은 우선순위로 돌렸어요. `python analysis/demo.py`가 물체 3개(바닥, 기둥, 상자와 기둥을 통과해 굴러가는 빨간 공)로 장면을 만들고, `brq-mcp`를 stdio로 띄워 `queue_add`로 렌더 3개와 QA 1개를 넣고, 작업마다 워커를 한 번씩 돌린 뒤 `render_status`, `qa_summary`, `contact_sheet`로 결과를 읽어요. 숫자는 `analysis/results.json`에, 콘솔 출력은 `analysis/demo_output.txt`에 있어요.

| 측정 | 값 |
|---|--:|
| 큐에 넣은 작업 / exit 0으로 끝난 작업 | 4 / 4 |
| 렌더한 프레임(3샷 x 8, 480x270, Cycles CPU, 샘플 16) | 24 |
| 프레임당 시간(프레임 파일 시각 기준) | 0.34-0.41초 |
| Blender 시작 포함 프레임당 시간 | 0.76초 |
| QA 작업(샘플 프레임 9개, 물체 3개) | 3.0초 |
| 보고된 겹침 / 심어 둔 겹침 | 1 / 1 (Pillar x Ball, 프레임 19·25·31) |
| `contact_sheet` 호출(8프레임) | 44-65ms |
| 스크립트 전체(작업 4개 + 결과 읽기) | 27.7초 |

- **QA 실행이 QA의 검증이에요.** 공은 25프레임 근처에서만 기둥과 교차하고 상자는 멀어요. 리포트에는 정확히 그 한 쌍만 나와요.
- **작은 작업은 시작 시간이 커요.** 작업마다 Blender를 새로 띄워요. 렌더 작업은 프레임 8장(프레임당 0.34-0.41초, 순수 렌더 약 3초)에 6.1초가 걸렸고, 나머지는 시작과 불러오기 시간이에요. 짧은 작업이 많다면 작업당 프레임 수를 늘리세요.
- **작업 시간은 1초 단위로 반올림돼요.** 데모가 워커가 도는 동안 `render_status`를 1초마다 조회하기 때문이에요.

<table><tr>
<td width="50%"><img src="assets/sheet-shot-b.png" alt="그림 1"><br><sub><b>그림 1</b> shot-b(프레임 19-26)의 실제 컨택트 시트: 공이 기둥에 파고들고 QA가 19·25·31프레임을 표시해요.</sub></td>
<td width="50%"><img src="assets/sheet-shot-a.png" alt="그림 2"><br><sub><b>그림 2</b> shot-a(프레임 1-8): 겹침 없음.</sub></td>
</tr><tr>
<td><img src="assets/sheet-shot-c.png" alt="그림 3"><br><sub><b>그림 3</b> shot-c(프레임 37-44): 카메라에서는 공이 상자 뒤로 지나가지만 교차하지는 않아요.</sub></td>
<td><img src="assets/results.ko.png" alt="그림 4"><br><sub><b>그림 4</b> <code>analysis/results.json</code>의 시트, QA 리포트, 작업별 시간.</sub></td>
</tr></table>

## ⚙️ 동작 방식

MCP 서버는 큐 파일만 편집하고, 워커가 그 파일을 소비해요.

```
brq-worker --blender "/path/to/blender"        # 반복 실행, 5초마다 확인
brq-worker --once                              # 작업 하나만 돌리고 종료
```

작업마다 워커는 `blender -b <project>/<blend> --python <pkg>/blender/<task>.py -- --out <dir> <args>`를 실행해요.

- `render`는 `frames/<name>/f####.png`를 써요. 인자: `--start N --end N --device cpu|gpu --samples N --percent N`(생략하면 장면의 원래 설정을 써요).
- `qa`는 프레임을 샘플링해 BVH 트리가 교차하는 메시 쌍을 `qa/<name>/report.json`에 써요. 인자: `--step 0.25 --ignore floor ground`. 장면은 수정하지 않아요.

스크립트는 `src/brq/blender/` 아래의 평범한 파일이라 직접 돌리려면 복사해 가도 돼요.

### 큐 파일 형식

`<queue dir>/queue.txt`(그리고 `hold.txt`)는 한 줄에 작업 하나, 탭으로 구분한 네 칸이에요.

```
name<TAB>프로젝트 기준 blend 경로<TAB>task<TAB>args
shot-01	scenes/a.blend	render	--start 1 --end 48 --device cpu
```

워커는 작업을 시작할 때 첫 줄을 지우고, 끝나면 `done.txt`에 `name<TAB>exit=<code><TAB>time`을 덧붙여요. 이름은 큐와 보류를 통틀어 유일해야 해요.

## ⚠️ 한계

- 큐 파일은 잠금이 없는 텍스트예요. `queue_add`가 워커가 작업을 꺼내는 바로 그 순간에 실행되면 줄 하나가 사라질 수 있어요. 워커 하나와 에이전트 하나면 괜찮고, 한 큐에 워커 여러 개는 쓰지 마세요.
- 실패한 작업은 `done.txt`에 기록되고 재시도하지 않아요. Blender 표준 출력은 저장하지 않아요.
- `render_status`는 워커가 쓴 것과 최근 프레임 파일만 보여 주며 프레임별 진행 막대는 없어요.
- 영상에서 컨택트 시트를 만들려면 `ffmpeg`가 필요하고, 이미지 폴더는 Pillow만 있으면 돼요. 이미지가 96장을 넘으면 고르게 솎아요.
- 겹침 검사는 메시 표면(BVH 교차)을 비교해서, 표면이 닿지 않고 한 물체가 다른 물체 안에 완전히 들어간 경우는 보고하지 않아요. `--step`초마다 샘플링하므로 샘플 사이의 짧은 접촉은 놓칠 수 있어요.
- Blender 5.2.4와 작은 합성 장면에서만 시험했어요. 위 숫자는 무거운 실제 장면에 대해 아무것도 말해 주지 않아요. 먼저 연습용 장면에서 시험해 보세요.
- 측정하면서 고친 것: 예전 `qa.py`는 BVH를 오브젝트 좌표계로 만들어서 모든 메시 쌍이 모든 프레임에서 겹친다고 보고했어요. 지금은 월드 좌표로 변환해요.

## 🛠️ 개발

```
pip install -e ".[test]" && pytest
BRQ_BLENDER=/path/to/blender python analysis/demo.py     # 결과 표를 재현해요
```

## ⭐ 도움이 됐다면

스타를 눌러 주시면 다른 분들이 찾기 쉬워져요. 다른 Blender 버전의 버그 제보를 특히 환영해요.

## 📄 라이선스

MIT
