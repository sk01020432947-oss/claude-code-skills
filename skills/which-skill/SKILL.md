---
name: which-skill
description: 같은 부탁에 여러 스킬이 겹칠 때 어느 것을 쓸지 정하는 선택 표. "발표자료·PPT·덱 만들어줘", "한글 파일·HWP·공문", "다듬어줘·퇴고·윤문", "위키에서 찾아줘·전에 정리한 것", "브라우저로 열어줘"처럼 스킬을 지정하지 않은 부탁을 받았을 때 먼저 읽고 한 개를 고른다. 스킬 이름을 직접 말했으면 쓰지 않는다.
---

# 어느 스킬을 쓸까 — 선택 표

고르는 법: 표에서 조건이 맞는 첫 줄을 쓴다. 둘이 남으면 주인님께 한 번만 묻는다. 고른 뒤에는 그 스킬의 SKILL.md를 읽고 따른다.

## 1. 발표자료

먼저 정할 것 두 가지 — 출력(HTML로 띄울지, PPTX 파일이 필요한지)과 쓰임(설교·강의·보고·영상).
설교·강의안 발표자료면 시작 전에 `awesome-ai-motion`을 쓸지 한 번 묻는다(전역 규칙 8).

| 조건 | 쓸 스킬 |
|---|---|
| 지정 없음, HTML이면 됨 | `monoline-deck` (가장 많이 씀) |
| 혼잡스 풍 모션 발표·영상형 | `kbg-발표자료` (자체 선택 안내가 있다) |
| PPTX 파일이 꼭 필요 | `claude-ppt`, 기존 양식에 채우기는 `ppt-template-fill` |
| 기존 PPTX를 고급스럽게 | `native-enhance-pptx` |
| 목회계획 당회 발표 | `churchplan-plan-compiler` |

HTML 덱 전체:

| 스킬 | 한 줄 |
|---|---|
| `monoline-deck` | 원고/자료를 주면 "흑백 라인아트 모션 발표자료"(HTML 덱)를 자동 생성. 순백 배경+잉크블랙, 프리텐다드 부분볼드 자막형 제목, 좌측 세로 스테퍼, 라인아트·목업·오프셋 그림자 박스, 순차 등… |
| `kbg-발표자료` | kbg 발표자료 선택 라우터. 유튜브 혼잡스(@honjobs) 채널 발표 영상의 화면 문법을 실측해 만든 5가지 HTML 모션 발표자료(1 클린 도식, 2 라인아트 내레이션, 3 손글씨 한 장 지도… |
| `kbg-발표자료(영상)` | kbg-발표자료(영상). 바이브랩스 영상 「녹음/녹화/편집/모션 그래픽까지 클로드 코드에게 완전히 맡겨봤습니다」(youtu.be/C-rzmH3571c)의 영상 제작 방식과 화면 스타일을 추출한 발표… |
| `blueprint-deck` | 원고/자료를 주면 "모눈종이 블루프린트 인포그래픽 발표자료"(HTML 덱)를 자동 생성. 옅은 회백 종이(#F6F6F3) + 청회색 모눈 격자 + 도면 프레임과 치수선 + 디자인툴 선택 핸들 + 흰… |
| `boneun-deck` | 원고/자료를 주면 "읽지 않고 보는 PPT"(오빠두엑셀×윤춘근 직장인 PPT 디자인 강의의 원칙 전체)를 적용한 발표자료(HTML 덱→PPTX)를 자동 생성. 특정 비주얼 스타일 재현이 아니라 제작… |
| `darkdoc-deck` | 원고/자료를 주면 "다크 시네마틱 다큐멘터리 발표자료"(HTML 덱)를 자동 생성. 근사흑(#0D0E13) 배경 + 어둡게 깐 풀블리드 영상/사진 + 좌측 정보블록(악센트 점 키커·2줄 볼드 헤드라… |
| `doodle-deck` | 원고/자료를 주면 "화이트보드 손그림 애니메이션 발표자료"(HTML 덱)를 자동 생성. 미색 종이 배경(#F5F3EF) + 소프트블랙 마커 선이 연필 쥔 손을 따라 그려지는 효과 + 파스텔 6색 채… |
| `editorial-mono-deck` | 원고를 주면 흑백 편집 매거진(에디토리얼) 스타일 PPTX를 생성. 웜 오프화이트 종이+잉크 블랙, 초대형 헤비 대문자 타이틀, 그레이스케일 사진, 넘버 서클·헤어라인 룰·메타 행이 특징. 사용자가… |
| `genie-deck` | 원고/자료를 주면 "딥퍼플 머티리얼 컨설팅 슬라이드"(HTML 덱)를 자동 생성. 옅은 회색 캔버스(#F2F5F7) + 흰 라운드 카드 + 딥퍼플(#562EA1) 단일 악센트 + 상단 파트 브레드크… |
| `notion-deck` | 원고/자료를 주면 "일러스트 친화형 워크스페이스 발표자료"(HTML 덱)를 자동 생성. 딥네이비(#0a1530) 히어로 밴드에 브랜드색 스티키 도트를 흩뿌리고, 흰 캔버스 위에 아홉 가지 파스텔 틴… |
| `sketch-deck` | Use when the user wants a "미색 종이 + 손그림 캐릭터 + 파랑 한 색 + 하단 대형 자막" explainer deck — 감자나라ai류 유튜브 설명영상(qNQ6fGB-cWA)… |
| `stepwire-deck` | 원고/자료를 주면 "스텝 파이프라인 해설 발표자료"(HTML 덱)를 자동 생성. 청흑(#061017) 배경 + 상단 ①—②—③ 스텝퍼·하단 진행 점의 단계 크롬 + 재료→도구→산출 3덩어리 흐름 +… |
| `stripe-deck` | 원고/자료를 주면 "밝은 핀테크 제품 발표자료"(HTML 덱)를 자동 생성. 순백 캔버스 상단 1/3에 크림·셔벗오렌지·라벤더·인디고·루비핑크 그라디언트 메시를 깔고, 그 위에 weight 300 … |
| `biz-infographic-deck` | 원고를 주면 네이비·플럼·레드·앰버 팔레트의 비즈니스 인포그래픽 PPTX를 생성. SMART 스텝 체인, 불스아이 타깃, 허브 다이어그램, 피라미드, 통계 카드, 간트 액션플랜, 2×2 매트릭스, … |
| `html-ppt` | HTML PPT Studio — 발표 현장용 HTML 덱 전문 스킬. 이 시스템의 덱 기본값이 아니며, 다음 세 경우에만 발동한다. (1) 프레젠터 모드 — 발표자 노트(逐字稿)·타이머·다음 슬라이… |

PPTX 쪽:

| 스킬 | 한 줄 |
|---|---|
| `claude-ppt` | Anthropic(클로드) 톤앤매너의 투자제안서·실적발표(IR) 파워포인트 슬라이드를 만드는 스킬. 베이지 배경 + 테라코타 메인 + 카드 레이아웃 + 거버닝 메시지 + 직각 차트의 5+2 타입 모… |
| `my-ppt` | 사용자 개인 브랜딩 규칙(Pretendard 폰트, 자기 로고, 16:9, 고정 레이아웃, 밀도 있는 본문, 영어 디자인 프롬프트)을 적용하는 PPT/슬라이드 제작 스킬. 사용자가 "/my-ppt"… |
| `ppt-maestro` | 회사·개인 서식 기반 PPT 총괄 스킬. (1) 샘플 PDF/PPTX/이미지에서 브랜드 스펙을 추출해 일관된 PPTX를 대량 생성, (2) 기존 PPTX 템플릿의 레이아웃을 유지한 채 내용만 교체(… |
| `ppt-master` | Post-router owner for authoring or regenerating presentation visuals through the PPT Master SVG pipeline: new … |
| `ppt-master-v6` | AI-driven presentation workflow for generating editable PPTX decks and slides, reconstructing page visuals, cr… |
| `ppt-template-fill` | Fill a raw PowerPoint (.pptx) template with new content by cloning and patching native slides — no SVG convers… |
| `native-enhance-pptx` | Enhance a finished PPTX while keeping visible content and layout stable. Use for adding or replacing speaker n… |
| `pptx-design-styles` | Use this skill whenever creating PPTX slides, presentations, or decks with any of these 30 modern design style… |
| `pptx-posters` | Creates and audits editable scientific posters in macro-free PowerPoint (.pptx) from author-approved local con… |

## 2. 한글 파일(HWP·HWPX)

| 하려는 일 | 쓸 것 |
|---|---|
| 읽기·표 뽑기·비교 | kordoc MCP `parse_document` (없으면 `read-hwp`) |
| 견본 서식 그대로 새 내용 | kordoc `parse_document(keep_layout_tables)` → `patch_document` |
| 양식 빈칸 채우기 | kordoc `parse_form` → `fill_form` |
| 견본 없이 새 공문·보고서 | `hwpx-doc-maker` 또는 kordoc `generate_document` |
| 공문 표기 규칙 맞추기 | `hwpx-gongmun-standardizer` |
| XML을 직접 만져야 하는 정밀 편집·쪽수 유지 | `hwpxskill` |
| HWP(5.x) 원본을 직접 수정 | `rhwp-edit`, 어려운 경우 `rhwp-advanced` |
| HWP → HWPX 변환 | kordoc `convert_to_hwpx` |
| 공익법인 서식 | `gongik-seosik`, 성안나장학재단 문서는 `sungahna-foundation` |

끝나면 kordoc `render_document`로 쪽을 확인한다.

## 3. 다듬기·퇴고·윤문

| 글 | 쓸 스킬 |
|---|---|
| AI가 쓴 티가 나는 글 | `korean-humanizer` |
| 사람이 쓴 글 일반 퇴고 | `toego-korean` |
| 설교 원고 | `sermon-toego-revision` |
| 출판 원고 교정·교열 | `publishing-proofreading` |
| 책 원고(책 프로젝트 카드) | `manuscript-reviewer` |
| 맞춤법만 | `korean-spell-check` |
| 작가·책 이름을 말했을 때만 | `adult-vocabulary-writing-coach`, `frontline-writing-coach`, `godowon-writing-coach`, `yuhongjun-writing-coach`, `classic-sentence-writing-coach` |

## 4. 내 자료에서 찾기

| 묻는 것 | 쓸 것 |
|---|---|
| 내 노트·위키에 뭐가 있나 | 알다 MCP `alda_search` → `alda_ask` (먼저) |
| 설교·논문 준비 전 재료 꺼내기 | `wiki-recall` (알다를 먼저 쓴다) |
| 볼트 구조·링크 정리 | `km-link-audit`, `km-link-strengthening`, `km-archive-reorganization` |
| 노트북LM 자료 | gemini-notebook MCP (없으면 `notebooklm`) |
| 새 자료를 위키에 넣기 | `wiki-ingest` — 위키를 알다로 일원화할지 정해지기 전까지만 |

## 5. 브라우저

데스크톱 앱 안에서는 앱이 준 브라우저 도구(Chrome 확장 또는 내장 브라우저)를 먼저 쓴다. 터미널 단독 작업에서만 `agent-browser` → `aside-browser` → `ego-browser` 순으로 쓴다. 세 스킬이 각자 "최우선"이라 적어 둔 문구는 이 순서로 읽는다.
