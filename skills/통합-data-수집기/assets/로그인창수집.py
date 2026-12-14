#!/usr/bin/env python3
"""로그인해 둔 전용 크롬 창으로 페이스북·쓰레드 화면을 열어 글을 읽고 raw/ 에 sns_login_*.json 으로 적는다.

    python3 로그인창수집.py --open     # 전용 창을 연다 — 사용자가 여기서 직접 로그인한다(한 번). 끝나면 창을 닫는다(⌘Q)
    python3 로그인창수집.py            # 로그인돼 있는 그 창으로 연결출처.json 의 login.urls 를 차례로 읽는다
    python3 로그인창수집.py --selfcheck

지키는 것 (2026-12-08 사용자 요청으로 만든 기능 — 이 세 줄은 바꾸지 않는다)
  · 아이디·비밀번호를 넣거나 보관하지 않는다. 로그인은 사용자가 --open 창에서 직접 한다.
  · 로그인 화면·보안 확인(checkpoint·captcha)이 나오면 그 화면은 건너뛰고 알린다. 우회하지 않는다 — 숨김 창·위장 설정 없이 보통 크롬 그대로.
  · 화면을 읽는 일은 통합수집기.js 그대로다: 화면에 보이는 글자를 옮겨 적는 것뿐, 서버에 따로 요청하지 않는다.
"""
import argparse, json, re, subprocess, sys, time
from pathlib import Path
from urllib.parse import quote, urlparse

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
LINKS = HERE / "연결출처.json"
DL = Path.home() / "Downloads"
PROFILE = Path.home() / "Library/Application Support/KBG-ARCHIVE-login"   # 로그인 쿠키가 들어 있다 — 밖으로 올리지 않는다
URLS = ["https://www.facebook.com/me", "https://www.threads.com/saved"]      # 연결출처.json 에 login.urls 가 없을 때
SITE = {"facebook": "페이스북", "threads": "쓰레드"}
# 창이 뒤에 있어도 스크롤 타이머가 멈추지 않게 한다 (위장이 아니라 절전 끄기)
AWAKE = ["--disable-background-timer-throttling", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding"]
WALL = re.compile(r"/(login|checkpoint|challenge|two_step_verification|two_factor|recover|consent)(/|\.php|$)", re.I)
CLICK = "[...document.querySelectorAll('button')].find((b) => b.textContent.startsWith(%s)).click()"
GUIDE = "data:text/html;charset=utf-8," + quote(   # --open 첫 탭: 평소 쓰는 크롬과 헷갈리지 않게 이 창이 무엇인지 적어 둔다
    "<title>KBG-ARCHIVE 로그인 창</title><body style='font:20px/1.7 -apple-system;margin:60px;max-width:640px'><h1>🔑 KBG-ARCHIVE 로그인 창</h1>"
    "<p>이 창의 옆 탭 두 개(<b>페이스북 · 쓰레드</b>)에서 직접 로그인하세요.<br>둘 다 로그인됐으면 이 크롬을 <b>⌘Q</b> 로 닫습니다.</p>"
    "<p style='color:#666;font-size:16px'>평소 쓰는 크롬과는 다른 창입니다 — 로그인은 이 창에서 해야 저장됩니다. 비밀번호는 이 프로그램이 보거나 보관하지 않습니다.</p>")
TEXT = "[...window.__snsCollector.store.values()].reduce((n, p) => n + p.raw_text.length, 0)"


def walled(href, has_password):
    """로그인·보안 확인 화면인가. 그러면 읽지 않고 물러난다."""
    return bool(has_password or WALL.search(urlparse(href).path))


def slug(url):
    u = urlparse(url)
    return re.sub(r"\W+", "_", u.hostname.split(".")[-2] + u.path).strip("_")


def chrome(profile, *args, front=False):
    return subprocess.run(["open", "-n", *([] if front else ["-g"]), "-a", "Google Chrome", "--args", f"--user-data-dir={profile}",
                           "--no-first-run", "--no-default-browser-check", *args], capture_output=True).returncode == 0


def notify(msg):   # 알림에는 건수와 사이트 이름만 싣는다 (남의 글·이름은 넣지 않는다)
    print(msg)
    subprocess.run(["osascript", "-e", f'display notification "{msg}" with title "KBG-ARCHIVE 로그인 창"'], capture_output=True)


class Cdp:
    """크롬 원격 조종 통로(웹소켓)에 명령 하나를 보내고 그 답을 기다린다."""
    def __init__(self, ws):
        self.ws, self.n = ws, 0

    def call(self, method, sid=None, **params):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params, **({"sessionId": sid} if sid else {})}))
        while True:
            r = json.loads(self.ws.recv(timeout=90))
            if r.get("id") == self.n:
                if "error" in r:
                    raise RuntimeError(f"{method}: {r['error'].get('message')}")
                return r.get("result", {})

    def js(self, sid, expr):
        r = self.call("Runtime.evaluate", sid, expression=expr, returnByValue=True)
        if "exceptionDetails" in r:
            raise RuntimeError("화면 스크립트 오류")
        return r["result"].get("value")


def read_page(cdp, url, minutes, src):
    """화면 하나를 열어 통합수집기를 돌리고 모은 글 목록을 돌려준다. 로그인·보안 확인 화면이면 None."""
    tid = cdp.call("Target.createTarget", url=url)["targetId"]
    sid = cdp.call("Target.attachToTarget", targetId=tid, flatten=True)["sessionId"]
    wall = lambda: walled(cdp.js(sid, "location.href"), cdp.js(sid, "!!document.querySelector('input[type=password]')"))
    try:
        for _ in range(30):
            time.sleep(1)
            if cdp.js(sid, "document.readyState") == "complete":
                break
        time.sleep(4)                                # 글이 그려질 틈
        if wall():
            return None
        cdp.js(sid, src)
        cdp.js(sid, CLICK % "'속도'")                # 천천히 (2초에 화면 0.6장)
        cdp.js(sid, CLICK % "'▶'")
        end, last, still = time.time() + minutes * 60, -1, 0
        # ponytail: 창이 다른 창에 완전히 가려지면 크롬이 그리기를 멈춰 글이 한동안 안 는다(2026-12-08 페이스북 15건에서 끝남).
        #           그래서 1분을 기다린다. 내내 가려져 있으면 그날은 맨 위 글만 읽힌다 — 창을 앞에 띄우는 것은 사용자 일을 끊어서 하지 않는다.
        while time.time() < end and still < 12:      # 1분 동안 글이 안 늘면 끝
            time.sleep(5)
            if wall():
                return None
            n = cdp.js(sid, TEXT)
            still, last = (still + 1, last) if n == last else (0, n)
        cdp.js(sid, "window.__snsCollector.backup(true)")
        return json.loads(cdp.js(sid, "JSON.stringify([...window.__snsCollector.store.values()])"))
    finally:
        cdp.call("Target.closeTarget", targetId=tid)


def run(urls, minutes, profile, out):
    from websockets.sync.client import connect
    if not profile.is_dir():
        return notify("아직 로그인한 적이 없습니다 — 연결 창에서 「로그인 창 열기」를 눌러 직접 로그인하세요")
    if subprocess.run(["pgrep", "-f", f"user-data-dir={profile}"], capture_output=True).returncode == 0:
        return notify("로그인 창이 열려 있어 읽지 못했습니다 — 그 크롬 창을 닫은 뒤(⌘Q) 다시 눌러 주세요")
    port = profile / "DevToolsActivePort"
    port.unlink(missing_ok=True)
    chrome(profile, "--remote-debugging-port=0", "--window-size=1100,900", *AWAKE, "about:blank")
    for _ in range(60):
        if port.exists() and len(port.read_text().split()) == 2:
            break
        time.sleep(0.5)
    else:
        return notify("크롬 창을 열지 못했습니다")
    src = (HERE / "통합수집기.js").read_text(encoding="utf-8")
    got, stuck = 0, []
    with connect("ws://127.0.0.1:{}{}".format(*port.read_text().split()), max_size=None, open_timeout=20) as ws:
        cdp = Cdp(ws)
        try:
            for url in urls:
                name = SITE.get(urlparse(url).hostname.split(".")[-2], urlparse(url).hostname)
                if name in stuck:                    # 그 사이트가 막혔으면 남은 화면도 두드리지 않는다
                    continue
                try:
                    data = read_page(cdp, url, minutes, src)
                except Exception as e:
                    print(f"  ⚠ 못 읽음 {slug(url)}: {e}")
                    continue
                if data is None:
                    stuck.append(name)
                elif data:
                    out.mkdir(parents=True, exist_ok=True)
                    tmp = out / f".sns_login_{slug(url)}.tmp"
                    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                    tmp.replace(out / f"sns_login_{slug(url)}.json")   # 같은 이름에 덮어쓴다 (화면마다 파일 하나)
                    got += len(data)
                    print(f"▶ 로그인 창 {slug(url)}: {len(data)}건")
        finally:
            try:
                cdp.call("Browser.close")
            except Exception:
                pass
    if got and out == RAW:                           # 자동 수집에게 "새로 읽을 것이 있다"고 알린다 (빈 신호 파일)
        (DL / f"tonghap_now_login_{int(time.time())}.json").write_text("{}", encoding="utf-8")
    notify(" · ".join([f"읽은 글 {got}건"] + [f"{s} 로그인 필요 — 「로그인 창 열기」에서 직접 로그인하세요" for s in stuck]))


def selfcheck():
    assert walled("https://www.facebook.com/login.php?next=x", False) and walled("https://www.facebook.com/checkpoint/1/", False)
    assert walled("https://www.threads.com/login", False) and walled("https://www.threads.com/saved", True)
    assert not walled("https://www.threads.com/saved", False) and not walled("https://www.facebook.com/profile.php?id=1", False)
    assert not walled("https://www.threads.com/@loginfan", False), "글쓴이 이름 속 login 은 벽이 아니다"
    assert slug("https://www.facebook.com/me") == "facebook_me" and slug("https://www.threads.com/@a.b") == "threads_a_b"
    assert "__snsCollector = { store, harvest, backup" in (HERE / "통합수집기.js").read_text(encoding="utf-8")
    print("selfcheck OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--open", action="store_true", help="로그인 창을 연다 (로그인은 사용자가 직접)")
    ap.add_argument("--minutes", type=float, default=4, help="화면 하나에 쓸 시간 (기본 4분, 통합수집기 자체 한도는 15분)")
    ap.add_argument("--url", nargs="+", help="시험용: 이 주소만 읽는다")
    ap.add_argument("--profile", type=Path, default=PROFILE, help="시험용: 다른 크롬 프로필 폴더")
    ap.add_argument("--out", type=Path, default=RAW, help="시험용: 결과를 적을 폴더")
    ap.add_argument("--selfcheck", action="store_true")
    a = ap.parse_args()
    if a.selfcheck:
        selfcheck()
    elif a.open:
        chrome(a.profile, GUIDE, "https://www.facebook.com/", "https://www.threads.com/login", front=True)
    else:
        saved = (json.loads(LINKS.read_text(encoding="utf-8")).get("login") or {}).get("urls") if LINKS.exists() else None
        run(a.url or saved or URLS, a.minutes, a.profile, a.out)
