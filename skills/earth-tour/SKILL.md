---
name: earth-tour
description: 구글 어스 스튜디오(Google Earth Studio)로 도시 여행 영상을 만든다 — 우주에서 첫 장소로 내려와, 장소마다 건물을 화면 왼쪽에 두고 머물며 사진 · 설명 카드와 내레이션을 보여 주고, 다음 장소로 날아간다. "구글 어스 여행 영상", "Earth Studio로 도시 투어", "우주에서 ○○로 내려가는 영상" 같은 부탁에 쓴다.
---

# earth-tour — 구글 어스 도시 여행 영상

Claude가 카메라 경로 파일(.esp)을 코드로 쓰고, 사용자가 구글 어스 스튜디오에서 가져와 렌더하고, Claude가 렌더 프레임 위에 사진 · 설명 카드와 목소리를 얹어 영상으로 만든다. 이 폴더의 스크립트는 로마 시험(2026-11)에서 실제로 렌더해 보며 고친 것이다. **아래 "규칙"은 바꾸지 않는다.**

## 준비

- 사용자: 크롬(데스크톱) + 구글 계정 + **구글 어스 스튜디오 사용 승인**(무료, https://www.google.com/earth/studio/ 에서 신청 → 승인 메일).
- 이 컴퓨터: Python 3.9 이상 + Pillow, ffmpeg, Node.js(`npx`). 없으면 설치를 도와준다(윈도우: `winget install Python.Python.3.12` · `winget install Gyan.FFmpeg` · `winget install OpenJS.NodeJS.LTS` · `python -m pip install pillow`). 윈도우에서는 `python3`가 스토어 안내로 연결될 수 있으니 `python`을 쓴다.
- **작업 폴더 경로는 영어로.** HyperFrames 0.8.169는 일부 한글 · 쉼표 폴더 아래에서 아무 말 없이 꺼진다.
- **명령은 모두 작업 폴더에서 실행한다.** 아래 `S`는 `.claude/skills/earth-tour/scripts`다(예: `python3 .claude/skills/earth-tour/scripts/make_tour.py tour.json`).

## 순서 (렌더는 한 번만)

| 단계 | Claude | 사용자 |
|---|---|---|
| ① 준비 확인 | 위 준비물을 확인한다 | |
| ② 장소 → 경로 | 장소마다 좌표 · 땅 높이 · 건물 높이 · 가장 긴 길이를 찾아(아래 "tour.json 값") `tour.json`을 쓰고(`templates/tour.example.json` 참고, 머무는 시간은 일단 25초, 비행 8초) `python3 S/make_tour.py tour.json`. 끝에 **OK**가 나와야 한다. 경로 그림(`<name> path.png`)을 보여 준다 | |
| ③ 미리보기 | 가져오는 법을 알려 준다 | 어스 스튜디오: 파일 → 가져오기 → 어스 스튜디오 프로젝트 → `<name>.esp` → 재생으로 미리보기(렌더는 아직) |
| ④ 대본 · 사진 | `narration.txt`(아래 형식)를 쓴다. 날짜 · 숫자는 출처로 확인하고, 엇갈리면 그 말은 뺀다. 장소마다 3~4문장, 해요체 한 줄 한 문장. 카드 사진은 위키미디어 공용의 퍼블릭 도메인 · CC0 · CC BY · CC BY-SA만, 장소마다 두 장. **하늘에서 보이지 않는 것**(안쪽 · 옛 그림 · 땅에서 본 모습)을 고른다 — 바깥을 위에서 본 사진은 배경 영상과 겹친다. **받기 전에 파일 이름 · 출처 페이지 · 작가 · 라이선스 · 크기(픽셀과 MB)를 말하고 허락을 받는다.** 허락을 받으면 원본 대신 가로 2000픽셀 안팎 판(`https://commons.wikimedia.org/wiki/Special:FilePath/<파일 이름>?width=2000`, 공용이 가까운 표준 크기로 줄 수 있다)을 작업 폴더의 `photos/`에 받는다. 작가 · 라이선스를 `cards.json`에 적고(`templates/cards.example.json`), `focus`는 사진을 본 뒤 정한다 | 사진 받기 허락 |
| ⑤ 목소리 | 붙여 넣을 대본을 준다(`#` · `@` 줄을 뺀 문장들, 한 줄에 한 문장). 권하는 도구는 **Vrew**(무료): 새로 만들기 → AI 목소리로 시작하기 → 붙여 넣기 → 목소리 고르기 → 자막(srt)과 소리(mp3) 내보내기 | 작업 폴더에 `voice.mp3` · `voice.srt`로 저장(저장 창이 지난번 폴더를 열면 작업 폴더로 바꾼다. 못 찾으면 Claude가 찾아 옮긴다) |
| ⑥ 길이 맞추기 | `python3 S/voice_times.py narration.txt voice.mp3 --srt voice.srt --tour tour.json --write`(자막 파일이 없는 도구면 `--srt` 없이: 문장 사이 쉼으로 자른다. 맨 앞에 버리는 문장을 넣었으면 `--lead`) → `python3 S/make_tour.py tour.json`(다시 **OK**) | 어스 스튜디오에 새 .esp를 가져와 **렌더**: 이미지 시퀀스(JPEG), 1920×1080, 폴더 고르기 |
| ⑦ 카드 · 합치기 | `python3 S/make_film.py --plan "<name>.plan.json" --frames <렌더 폴더> --times voice_times.json --cards cards.json --out film` → film 폴더에서 `npx --yes hyperframes@0.8.169 check`(영상 파일을 못 읽었다 `ERR_NO_BUFFER_SPACE`고 하면 한 번 더 돌린다) → `snapshot`으로 장면 몇 장을 보여 준다 → 좋다고 하면 `render -o renders/tour.mp4` | 장면 확인 |

## tour.json 값 (오래 찾지 않는다)

| 값 | 뜻 | 어디서 · 얼마나 정확히 |
|---|---|---|
| lat, lon | 건물 가운데 | OpenStreetMap(Nominatim) · 위키백과. 수십 m 틀려도 괜찮다 |
| ground | 그 자리 땅의 해발 높이(m) | **10 m쯤 틀려도 괜찮다**(카메라는 수백 m 위). 위키백과의 그 도시 · 동네 해발 높이나 고도 API 값을 쓰고, 정밀 지형 자료를 찾느라 시간을 쓰지 않는다 |
| height | 건물 높이(m) | 위키백과 |
| size | 위에서 본 가장 긴 길이(m). 타원은 긴 지름, 현관이 붙은 건물은 현관까지 | 위키백과 · 지도. 카메라 거리 = 2.65 × size(280~900 m)라 작은 건물은 모두 280 m |
| date | 해 위치를 정하는 날(현지 해 시각 13:30으로 계산) | 그림자가 짧은 봄~여름 날짜를 권한다. 비우면 2026-11-06 |
| stay, fly | 머무는 초, 그 장소로 오는 비행 초 | 처음엔 25 · 8, 목소리를 만든 뒤 ⑥에서 voice_times.py가 채운다 |

## narration.txt 형식

```
# intro
오늘은 우주에서 곧장 이탈리아 로마로 내려가 볼게요.
# place: Colosseum
콜로세움은 서기 80년에 완공된, 고대 로마에서 가장 큰 원형 경기장이에요.
@
여기서 검투사 경기와 맹수 사냥이 열렸어요.
# flight
이제 판테온으로 날아가 볼게요.
# place: Pantheon
...
```

- `# intro`는 우주에서 내려오는 동안 말한다: 1초에 시작해 11.7초 전에 끝나야 하니 **약 10초, 두 문장쯤**.
- `# place:` 뒤 이름은 tour.json의 name과 같게, 같은 순서로.
- `@` 줄 다음 문장에서 카드가 두 번째 사진으로 바뀐다.
- `# flight`는 앞 장소를 떠나기 1초 전부터 말한다.

## 규칙 (로마 시험에서 겪고 고친 것 — 바꾸지 않는다)

- .esp 값: 경도 (lon+180)/360, 위도 (lat+89.9999)/179.9998, 고도 ((해발 m+500)/65,117,981)^(1/15), 방위/360, 기울기/180, 키프레임 시각 = 프레임/전체.
- 방위는 0~360°만. 약 −95° 아래로 가면 그 키프레임부터 뒤가 모두 엉뚱하게 읽힌다. `make_tour.py`가 카메라 도는 방향을 골라 맞춘다.
- 키프레임을 매 프레임에 두면 어스 스튜디오 탭이 멈춘다. 필요한 자리에만 둔다.
- 키프레임을 직선으로 이으면 화면이 키프레임마다 툭 튄다. 곡선 손잡이를 단다.
- 손잡이 시간 길이를 정확히 1/3로 두면 어스 스튜디오가 한 구간 내내 멈췄다가 튄다. 0.33을 쓴다. `make_tour.py`가 어스 스튜디오 계산(es_engine.py)으로 모든 프레임을 확인하니 **OK가 아니면 렌더하지 않는다.**
- 렌더 창 미리보기가 흰 화면(깨진 그림 표시)이면 3D 화면이 끊긴 것: 페이지를 새로고침하고 저장한 프로젝트를 다시 연다.
- 렌더 중에는 그래픽 카드를 많이 쓰는 다른 일(녹화 등)을 줄인다.

## 화면 표시 (빼지 않는다)

- 구글 어스 화면을 쓰면 Google Earth와 이미지 제공처를 계속 보여야 한다. 로고는 렌더에 박혀 나오고, 제공처(렌더 폴더의 `ImagerySources.txt`)는 `make_film.py`가 왼쪽 아래에 넣는다.
- 카드 사진 아래에 작가와 라이선스를 적는다(CC BY · CC BY-SA는 필수).
