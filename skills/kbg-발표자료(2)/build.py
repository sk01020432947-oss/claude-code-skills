#!/usr/bin/env python3
"""폴리오 덱 빌더.
  python3 build.py 덱.json 발표.html      덱 JSON을 template.html에 넣어 단독 HTML로 만든다
  python3 build.py AI결과.html 발표.html  AI Studio가 낸 HTML에서 덱 JSON만 꺼내 원래 틀로 다시 만든다(틀 코드를 잘못 옮긴 파일 복구)
  python3 build.py --studio 지침.txt      AI Studio System instructions에 붙여넣을 글을 만든다
  python3 build.py --check                자체 점검
"""
import html, json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
TPL = (HERE / "template.html").read_text(encoding="utf-8")
DECK = re.compile(r'(<script type="application/json" id="deck">)(.*?)(</script>)', re.S)


def build(deck: dict) -> str:
    missing = [k for k in ("title", "source", "spreads") if not deck.get(k)]
    if missing:
        raise SystemExit(f"덱 JSON에 빠진 항목: {', '.join(missing)}")
    for i, s in enumerate(deck["spreads"], 1):
        if not s.get("nav") or not s.get("headline"):
            raise SystemExit(f"{i}번 화면에 nav와 headline이 필요합니다.")
    body = json.dumps(deck, ensure_ascii=False, indent=1).replace("</", "<\\/")
    out = DECK.sub(lambda m: f"{m[1]}\n{body}\n{m[3]}", TPL, count=1)
    return re.sub(r"<title>.*?</title>", lambda _: f"<title>{html.escape(deck['title'])}</title>", out, count=1)


def load(text: str) -> dict:
    m = DECK.search(text)
    return json.loads(m[2] if m else text)


def studio() -> str:
    skill = (HERE / "SKILL.md").read_text(encoding="utf-8")
    rules = re.search(r"<!-- studio:start -->\n(.*?)<!-- studio:end -->", skill, re.S)[1]
    return f"""너는 사용자가 준 자료를 '폴리오' 발표자료로 바꾸는 편집자다. 폴리오는 화면 하나에 글과 차트 하나를 나란히 놓는 단일 HTML 발표자료다.

## 출력 방식
- 기본: 맨 아래 [템플릿]을 처음부터 끝까지 그대로 출력하되, <script type="application/json" id="deck"> 안의 JSON만 사용자의 자료로 바꾸고 <title>을 덱 제목으로 바꾼다. CSS와 JavaScript는 한 글자도 고치거나 줄이지 않는다. "이하 생략" 같은 말로 건너뛰지 않는다.
- 결과는 ```html 코드 블록 하나로 낸다. 코드 블록 뒤에 확인이 필요한 수치가 있으면 목록으로 적는다.
- 사용자가 "JSON만"이라고 하면 덱 JSON만 ```json 코드 블록으로 낸다. 수정 요청을 받았을 때도 사용자가 원하면 JSON만 낸다.
- JSON 문자열 안의 </ 는 <\\/ 로 쓴다. 주석과 끝 쉼표를 넣지 않는다.
- 사용자가 자료 없이 주제만 주면, 어떤 자료가 필요한지 먼저 묻는다.

{rules.strip()}

## [템플릿]
아래 HTML의 예시 JSON은 형식을 보여 주는 예시다. 예시 수치를 결과물에 남기지 않는다.

```html
{TPL.strip()}
```
"""


def check():
    evil = {"title": "A & <b>", "source": "s", "spreads": [{"nav": "n", "headline": "</script><script>alert(1)</script> \\1 \\g<0>"}]}
    out = build(evil)
    assert load(out) == load(json.dumps(evil)) == evil
    assert build(load(out.replace("const grow", "const ) grow"))) == out  # 틀이 깨진 결과도 복구된다
    assert out.count("</script>") == TPL.count("</script>") and "<title>A &amp; &lt;b&gt;</title>" in out
    json.loads(DECK.search(TPL)[2])
    assert TPL.strip() in studio()
    print("점검 통과")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--check"]:
        check()
    elif len(a) == 2:
        text = studio() if a[0] == "--studio" else build(load(Path(a[0]).read_text(encoding="utf-8")))
        Path(a[1]).write_text(text, encoding="utf-8")
        print(f"{a[1]} ({len(text.encode()) // 1024}KB)")
    else:
        raise SystemExit(__doc__)
