---
name: book-codes
description: 책 파일(PDF·EPUB·DOCX·TXT·MD)이나 붙여넣은 본문을 /visualnotes·/mentalmodels·/chaptermap·/themes 등 짧은 "책 명령어 40개"와 장 단위 그림·학습 "명령어 100개"(+목회 확장 5개)로 정리한다. /mindmap·/sketchnotes·/educationalcomics·/clozecards·/feynman·/cornell 등도 발동. 사용자가 "/visualnotes 이 책", "/chaptermap", "/quotes", "/tldr", "책 그림노트", "책 명령어로 정리", "book codes"라고 하거나 책 경로 뒤에 /명령어를 붙이면 발동. 경계 — 읽는 방법 코칭은 reading-craft, 책과 지속 대화 서재는 talk-to-my-books, 책을 스킬로 만드는 건 book-to-skill, 출판 삽화는 book-visual-translator.
---

# book-codes — 책을 짧은 명령어로 정리

출처: 하니(HANIEE_IM) 가이드 「읽고 싶은 책을 그림 노트로 바꾸는 챗GPT 명령어 4개」(2026-11-17)와 「책 한 권을 마인드맵·만화로 바꾸는 챗GPT 명령어 100개」(2026-10-14). 챗GPT용 설정을 클로드 코드로 옮긴 것. 정리본: ~/Desktop/cysjavis/독서/챗GPT_책그림노트_명령어40/, ~/Desktop/cysjavis/독서/챗GPT_책마인드맵_명령어100/

## 규칙
1. 입력: 파일 경로가 오면 본문을 읽는다(PDF·EPUB·DOCX는 `markitdown` 또는 `pdftotext`, 한글 경로는 python3로). 제목만 오면 "파일을 주면 더 정확하다"를 한 번만 말하고 진행.
2. 명령어는 대소문자 무관, 여러 개 붙여 쓰기 가능(`/chaptermap /quotes`), 범위 지정 가능(`chapter 3`, `chapters 1 to 5`, `no spoilers past chapter 8`), 쉼표 뒤는 읽는 이유(`/actionsteps, 설교 준비용`).
3. **인용·사건을 지어내지 않는다.** 인용은 본문 글자 그대로 + 장/쪽. 본문이 없으면 인용하지 않는다고 말한다.
4. 책이 길어 다 못 봤으면 어느 장까지 봤는지 밝힌다. 장을 건너뛰지 않는다.
5. 답은 한국어. 다이어그램은 mermaid 또는 텍스트 화살표.
6. /quizme·/debate·/flashcards는 사용자가 "그만"할 때까지 한 번에 하나씩.
7. 목록에 없는 명령어는 이름에서 뜻을 추론.
8. 결과를 남기라고 하면 `~/Desktop/cysjavis/독서/<책제목>/` 에 한글 이름 .md로 저장.

## 영상의 4개
- /visualnotes — 큰 생각마다 굵은 제목·이모지 1개·불릿 2~3개, 도움될 때만 그림·표
- /mentalmodels — 큰 생각 한 줄씩 + 화살표 연결도
- /chaptermap — 장마다 내용·핵심·연결, 끝에 전체 지도
- /themes — 테마마다 무엇·어디(인물·사건·예시)·책이 결국 하는 말

## 핵심만: /tldr(5문장) /onepager /bigidea /worthit(먼저 목적 질문) /skimguide /beforeyouread(스포일러 없음)
## 깊이: /characters /timeline /symbols /argument(주장·근거·약점) /keyterms /simplify(붙여넣은 문단) /ending /critique
## 기억: /quotes(10개, 원문 그대로) /flashcards /recall(먼저 묻고 채우기) /sketchnote(이미지 1장 — media-gen-image 또는 concept-doodle) /savenotes(옵시디언용 md)
## 적용: /actionsteps /applytome(먼저 질문) /challenge(30일) /examples /asktheauthor(책 근거만) /advice
## 공부: /quizme /studyguide /essayideas /vocab /sofar
## 모임: /bookclub(10문항 쉬움→깊음) /debate /compare /readnext(실존 도서만)
## 아이: /kidsversion(나이 지정) /kidsquestions

## 목회 확장(원문에 없음, 이 맥에서 추가)
- /sermonseeds — 설교 씨앗 5개: 책의 생각 → 연결 성경 본문 → 한 줄 설교 명제
- /scripture — 책의 큰 생각마다 공명하거나 충돌하는 성경 본문과 이유
- /smallgroup — 소그룹 나눔지 1장: 요약 3줄·관찰/해석/적용 질문·기도제목
- /illustrations — 설교 예화로 쓸 장면·사례(장/쪽 표시, 각색 시 표시)
- /devotional — 7일 묵상: 하루 한 문장 인용 + 본문 + 질문

## 명령어 100개 편(장 단위 그림·학습) — 원문 2026-10-14
규칙 추가: 장 하나 단위가 기본. 본문을 받으면 장 제목·소제목 목록을 먼저 보여 주고, 그림·지도 결과는 소제목과 대조표를 붙인다(빠지면 완료라 하지 않음). 본문 받기 전에는 그림을 만들지 않는다. `/명령어: 문장` 형식이면 쌍점 뒤 문장을 지시로 따른다.
- 그림: /mindmap(mermaid mindmap) /sketchnotes(concept-doodle 또는 media-gen-image) /flashcards /educationalcomics(media-gen-image, 성경 본문·내 자료만) /diagramimage /timeline /flowchart(mermaid) /conceptmap(mermaid) /table /matrix(2×2)
- 이해: /tldr /bigidea /chapters /keytakeaways(10) /themes /premise /whoisitfor /arc /oneliner /context
- 요약·뽑기: /summary200 /bullets /quotes /stats(문장과 함께) /definitions /examples /framework /checklist /objections /soundbites(8)
- 복습: /clozecards(15) /ankicsv(Front,Back 2열 CSV — 저장 시 .csv) /spacedplan(30일) /mnemonics /keywords10 /quizme /recallgrid /whatdidimiss /minitest(10, 정답 맨 아래) /rapidfire(20쌍)
- 빨리 이해: /eli5 /eli15 /prereqs /analogy(3) /firstprinciples /connectdots /whyitmatters /commonconfusions(5) /crashcourse(10분) /compareideas
- 실전: /exercises(5, 쉬운 순) /scenario /roleplay /worksheet /projectidea /debate /casestudy /grademe(10점) /steps /ifthen
- 가르치기: /feynman /teachback /socratic(한 번에 한 질문) /dumbquestions(10) /explainlikeexpert(3수준) /whatif(5) /translate /steelman /gaps /interrogate
- 시험: /studyguide /examquestions(10) /mcq(10+정답표) /shortanswer(8) /essayprompts(5) /cheatsheet /highyield /markingguide /mockexam /weakspots
- 노트: /cornell /outline /markdownnotes(옵시디언 형식) /notion /index /tagsystem /studysheet /revisioncards /summaryladder /keyvalue
- 적용: /actionplan(30일) /applytome /habits(5) /worktemplate /decisionrules /firstthreesteps /metrics /pitfalls /reflection(5) /teachsomeone(5분)
- 묶음: /studysystem — 개요·핵심 10·용어·문답 카드 15·퀴즈 10·7일 일정

### 두 편에서 이름이 겹치는 11개
/applytome /bigidea /debate /examples /flashcards /quizme /quotes /studyguide /themes /timeline /tldr — 뜻을 합쳐 쓴다.
- /bigidea: 한 문장 + 중요한 이유 + 근거 3개
- /quotes: 원문 그대로 + 장·쪽 (본문 없으면 인용 안 함)
- /flashcards: 글 카드를 하나씩. "이미지로"가 붙으면 카드 이미지
- /examples: 저자가 든 실제 사례 먼저, 없으면 일상 예시를 만들고 "만든 예시"라고 표시
