#!/usr/bin/env python3
"""설교 폴더를 훑어 본문(책 장:절)별 색인을 만든다. 표준 라이브러리만 쓴다.
사용: python3 sermon_index.py [폴더 ...] [--query "롬 8"]
ponytail: 파일명과 .md/.txt/.html 앞부분만 본다. hwpx·docx 본문은 읽지 않는다(필요하면 kordoc로 뽑아 .md로 둔다)."""
import os, re, sys, unicodedata
BOOKS = "창세기 창 출애굽기 출 레위기 레 민수기 민 신명기 신 여호수아 수 사사기 삿 룻기 룻 사무엘상 삼상 사무엘하 삼하 열왕기상 왕상 열왕기하 왕하 역대상 대상 역대하 대하 에스라 스 느헤미야 느 에스더 에 욥기 욥 시편 시 잠언 잠 전도서 전 아가 아 이사야 사 예레미야 렘 예레미야애가 애 에스겔 겔 다니엘 단 호세아 호 요엘 욜 아모스 암 오바댜 옵 요나 욘 미가 미 나훔 나 하박국 합 스바냐 습 학개 학 스가랴 슥 말라기 말 마태복음 마 마가복음 막 누가복음 눅 요한복음 요 사도행전 행 로마서 롬 고린도전서 고전 고린도후서 고후 갈라디아서 갈 에베소서 엡 빌립보서 빌 골로새서 골 데살로니가전서 살전 데살로니가후서 살후 디모데전서 딤전 디모데후서 딤후 디도서 딛 빌레몬서 몬 히브리서 히 야고보서 약 베드로전서 벧전 베드로후서 벧후 요한일서 요일 요한이서 요이 요한삼서 요삼 유다서 유 요한계시록 계".split()
ABBR = {BOOKS[i]: BOOKS[i + 1] for i in range(0, len(BOOKS), 2)}
ALT = "|".join(sorted(BOOKS, key=len, reverse=True))
REF = re.compile(rf"(?<![가-힣])({ALT})\s*(\d{{1,3}})\s*(?:장|:|편)\s*(\d{{1,3}})?(?:\s*[-~]\s*(\d{{1,3}}))?")
ROOTS = [os.path.expanduser(p) for p in ("~/Desktop/cysjavis/설교",)]

def refs(text):
    out = set()
    for b, ch, v1, v2 in REF.findall(unicodedata.normalize("NFC", text)):
        out.add((ABBR.get(b, b), int(ch), int(v1) if v1 else 0, int(v2) if v2 else (int(v1) if v1 else 0)))
    return out

def scan(roots):
    idx = {}
    for root in roots:
        for d, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(d, f); head = ""
                if f.lower().endswith((".md", ".txt", ".html")):
                    try: head = open(p, encoding="utf-8", errors="ignore").read(3000)
                    except OSError: pass
                for r in refs(f) | refs(head[:600]):
                    idx.setdefault(r, []).append(p)
    return idx

def overlaps(a, b):
    return a[0] == b[0] and a[1] == b[1] and (a[2] == 0 or b[2] == 0 or (a[2] <= b[3] and b[2] <= a[3]))

def main(argv):
    q = None
    if "--query" in argv:
        i = argv.index("--query"); q = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    idx = scan(argv or ROOTS)
    if q:
        want = refs(q if re.search(r"[:장편]", q) else q + "장")
        hits = {r: ps for r, ps in idx.items() if any(overlaps(r, w) for w in want)}
    else:
        hits = {r: ps for r, ps in idx.items() if len(set(ps)) > 1}
    for (b, ch, v1, v2), ps in sorted(hits.items(), key=lambda kv: (BOOKS.index(kv[0][0]), kv[0][1:])):
        print(f"{b} {ch}" + (f":{v1}" + (f"-{v2}" if v2 != v1 else "") if v1 else ""))
        for p in sorted(set(ps)): print("   ", p.replace(os.path.expanduser("~"), "~"))
    print(f"# 색인 {len(idx)}개 본문, 표시 {len(hits)}개", file=sys.stderr)

def demo():
    assert refs("2026-03-01 롬 8:1-11 정죄함이 없나니.md") == {("롬", 8, 1, 11)}
    assert refs("로마서 8장 강해") == {("롬", 8, 0, 0)}
    assert refs("시편 23편") == {("시", 23, 0, 0)}
    assert refs("다시 3:1") == set()          # '시'가 낱말 안에 있으면 잡지 않는다
    assert overlaps(("롬", 8, 1, 11), ("롬", 8, 9, 17)) and not overlaps(("롬", 8, 1, 4), ("롬", 8, 5, 9))
    print("ok")

if __name__ == "__main__":
    demo() if sys.argv[1:] == ["--demo"] else main(sys.argv[1:])
