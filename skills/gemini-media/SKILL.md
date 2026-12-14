---
name: gemini-media
description: 클로드 코드를 메인으로 두고, 영상 분석·음성 요약·이미지 분석·이미지 생성 같은 멀티모달 일만 공식 안티그래비티 CLI(agy, Gemini 4 Neon)에 맡겨 결과를 받아온다. "이 영상 분석해줘(유튜브 URL·mp4)", "이 녹음/팟캐스트 요약해줘(mp3·m4a)", "이 사진 분석", "그림 그려줘/콘티 이미지" 요청에 쓴다. 텍스트 기획·글쓰기는 클로드가 직접 한다.
---

# gemini-media — 클로드 코드 + 제미나이 4 네온 분업

출처: 시민개발자 구씨(Citizen Developer 9c), 「클로드 코드 쓰는데 제미나이 4로 갈아탈까?」 https://www.youtube.com/watch?v=db2w_hnDKTo (2026-12-12). 설치·실측 2026-12-12 (agy 1.5.29).

## 언제 쓰나
| 일 | 누가 |
|---|---|
| 영상(URL·mp4)을 소리까지 통째로 분석 | **agy (Neon)** — 클로드는 스틸컷만 본다 |
| 음성·팟캐스트·설교 녹음 요약 | **agy** |
| 이미지 생성(나노 바나나 3) | **agy** — 클로드는 직접 못 그린다 |
| 분석 결과로 기획·카피·설교 적용·규칙 고르기 | **클로드** |

## 실행
```bash
G=~/.claude/skills/gemini-media/scripts/gm.sh
bash $G video "https://www.youtube.com/watch?v=..."      # 영상
bash $G video ./my_shorts.mp4
bash $G audio ./podcast.mp3 "우리 교회에 적용할 점 3개"   # 100MB 넘으면 자동으로 32k 사본
bash $G image ./photo.jpg
bash $G gen  "노란 우산과 검은 고양이, 수채화, 16:9"      # 실패 시 20·80초 간격 재시도
bash $G ask  "자유 지시"
```
- 결과는 `./gemini_out/<mode>_<시각>.md` 경로가 stdout 마지막 줄. 그 파일을 Read해서 이어서 쓴다.
- 환경변수: `GM_MODEL`(기본 `gemini-4-neon-medium`; 가벼운 일은 `gemini-4-neon-low`, 무료는 `gemini-4-hydrogen-medium`), `GM_TRIES`(3), `GM_TIMEOUT`(900s), `GM_OUT`.
- 사용자가 결과를 "보기 좋게" 원하면 결과 md를 한국어 HTML 한 장으로 만든다.

## 꼭 지킬 것
1. **agy를 수정·우회하지 않는다.** OAuth 토큰을 꺼내 다른 프로그램에서 쓰지 않는다. 계정 공유·풀링 금지(약관 6조). 수정하지 않은 `agy -p` 호출은 약관·FAQ가 허용(2026-12-12 확인: https://antigravity.google/terms , https://antigravity.google/docs/faq ).
2. 사용량은 토큰 없이 `agy usage`로 본다. Gemini 주간 잔량이 20% 아래면 사용자에게 먼저 알린다. 앱의 *AI credit overages*는 꺼 둔 상태를 유지한다.
3. 한 번에 여러 장 생성을 몰아 요청하지 않는다(서버 용량 오류). 장당 1회 호출.
4. 결과에 "확인 불가"가 있으면 클로드가 메우지 않는다.
5. 개인정보가 담긴 녹음·사진(교인 상담 등)은 보내기 전에 사용자에게 묻는다.

## 검증
`agy -p "연결 확인이라고만 답해" --model gemini-4-neon-low` → "연결 확인". 2026-12-12 실측: 연결 6.7초, `say`로 만든 한국어 음성 mp3 → 내용·타임스탬프 정확.
