---
name: log-papercut
description: 스킬·도구·훅이 오류를 내거나 우회로가 필요했을 때 한 줄 신고를 남긴다. 작업은 계속한다.
---
# log-papercut (우버 papercut 방식)

스킬이나 도구가 기대와 다르게 동작해 우회했을 때만 쓴다. 작업을 멈추지 않는다.
아래 한 줄을 `~/Desktop/cysjavis/ledger/papercut/papercut.jsonl`에 덧붙인다(python3로 append).

{"date":"YYYY-MM-DD","skill":"<스킬·도구 이름>","tried":"<하려던 일>","command":"<실행한 명령>","expected":"<기대>","actual":"<실제>","fix":"<고치는 방법 제안>"}

비밀키·개인정보·파일 본문은 적지 않는다. 같은 세션에서 같은 문제는 한 번만 적는다.
