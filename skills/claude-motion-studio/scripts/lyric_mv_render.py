#!/usr/bin/env python3
"""장면계획.json + 분석.json + 노래 → 종이접기풍 뮤비 mp4 (영상 AI 없이 코드로 그림)
사용: python3 그리기.py <작업폴더> [--sheet]   (--sheet: 영상 대신 검수용 컷 8장 한 장으로)
작업폴더에 노래.wav · 분석.json · 장면계획.json 이 있어야 한다. 의존: Pillow, numpy, ffmpeg
새 모티프는 MOTIFS 에 함수 하나 추가하면 된다: f(d, w, h, t, beat) — t는 장면 안 진행(0~1), beat는 박자 맥동(0~1)
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # 2배로 그린 뒤 줄여 계단 현상 제거
FONT = next(p for p in [os.path.expanduser("~/Library/Fonts/GmarketSansTTFBold.ttf"),
                        "/System/Library/Fonts/AppleSDGothicNeo.ttc"] if os.path.exists(p))


def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def paper(d, pts_or_box, fill, kind="poly", sh=(10, 12)):
    """색종이 한 장: 그림자 먼저, 그다음 면. kind = poly | ellipse | rect"""
    dx, dy = sh[0] * S, sh[1] * S
    shadow = (0, 0, 0, 45)
    if kind == "poly":
        d.polygon([(x + dx, y + dy) for x, y in pts_or_box], fill=shadow)
        d.polygon(pts_or_box, fill=fill)
    else:
        x0, y0, x1, y1 = pts_or_box
        f = d.ellipse if kind == "ellipse" else d.rectangle
        f((x0 + dx, y0 + dy, x1 + dx, y1 + dy), fill=shadow)
        f(pts_or_box, fill=fill)


def star(cx, cy, r1, r2, n=5, rot=0):
    return [(cx + (r1 if i % 2 == 0 else r2) * math.cos(rot + i * math.pi / n),
             cy + (r1 if i % 2 == 0 else r2) * math.sin(rot + i * math.pi / n)) for i in range(2 * n)]


def heart(cx, cy, r):
    return [(cx + r * 16 * math.sin(a) ** 3 / 16,
             cy - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
            for a in np.linspace(0, 2 * math.pi, 60)]


# ---------- 모티프 ----------
def window_sun(d, w, h, t, beat):
    sy = h * (0.75 - 0.35 * t)
    for k in range(12):  # 빛살
        a = k * math.pi / 6 + t * 0.8
        r0, r1 = 120 * S, (190 + 18 * beat) * S
        b = 0.09
        paper(d, [(w / 2 + r0 * math.cos(a - b), sy + r0 * math.sin(a - b)),
                  (w / 2 + r1 * math.cos(a), sy + r1 * math.sin(a)),
                  (w / 2 + r0 * math.cos(a + b), sy + r0 * math.sin(a + b))], (255, 214, 102), sh=(4, 5))
    r = (95 + 6 * beat) * S
    paper(d, (w / 2 - r, sy - r, w / 2 + r, sy + r), (255, 170, 60), "ellipse")
    # 창틀 (화면 가장자리를 덮는 액자)
    fr = (150, 110, 80)
    m, bar = 90 * S, 26 * S
    for box in [(0, 0, w, m), (0, h - m, w, h), (0, 0, m, h), (w - m, 0, w, h),
                (w / 2 - bar / 2, 0, w / 2 + bar / 2, h), (0, h / 2 - bar / 2, w, h / 2 + bar / 2)]:
        paper(d, box, fr, "rect", sh=(6, 8))
    # 창이 열리는 커튼
    cw = (w / 2 - m) * (1 - min(1, t * 2.5))
    paper(d, [(m, m), (m + cw, m), (m + cw * 0.8, h - m), (m, h - m)], (240, 120, 120))
    paper(d, [(w - m, m), (w - m - cw, m), (w - m - cw * 0.8, h - m), (w - m, h - m)], (240, 120, 120))


def bird(d, w, h, t, beat):
    for i, (x, y, r) in enumerate([(0.2, 0.25, 70), (0.55, 0.18, 50), (0.85, 0.3, 60)]):  # 구름
        cx = (x + 0.05 * math.sin(t * 3 + i)) * w
        for ox, oy, rr in [(-1, 0.2, 0.8), (0, 0, 1), (1, 0.2, 0.8)]:
            paper(d, (cx + ox * r * S - rr * r * S, y * h + oy * r * S - rr * r * S,
                      cx + ox * r * S + rr * r * S, y * h + oy * r * S + rr * r * S), (255, 255, 255), "ellipse", sh=(5, 6))
    paper(d, [(0, h * 0.62), (w * 0.75, h * 0.58), (w * 0.75, h * 0.62), (0, h * 0.67)], (130, 90, 60))  # 가지
    for k in range(4):  # 잎
        lx = w * (0.15 + 0.15 * k)
        paper(d, [(lx, h * 0.62), (lx + 40 * S, h * 0.52), (lx + 80 * S, h * 0.6)], (110, 170, 90), sh=(4, 5))
    bx, by = w * 0.58, h * 0.47
    nod = 0.35 * beat
    paper(d, (bx - 85 * S, by - 60 * S, bx + 85 * S, by + 60 * S), (250, 200, 70), "ellipse")  # 몸
    hx, hy = bx + 70 * S * math.cos(-0.6 + nod), by - 70 * S + 20 * S * nod
    paper(d, (hx - 48 * S, hy - 48 * S, hx + 48 * S, hy + 48 * S), (250, 200, 70), "ellipse")  # 머리
    paper(d, [(hx + 40 * S, hy - 8 * S), (hx + 80 * S, hy + 4 * S), (hx + 40 * S, hy + 16 * S)], (240, 130, 50), sh=(3, 3))
    d.ellipse((hx + 6 * S, hy - 18 * S, hx + 22 * S, hy - 2 * S), fill=(59, 58, 54))
    paper(d, [(bx - 70 * S, by - 10 * S), (bx + 10 * S, by - 30 * S + 30 * S * beat), (bx - 10 * S, by + 40 * S)],
          (235, 170, 50), sh=(4, 4))  # 날개
    for k in range(3):  # 음표
        p = (t * 2 + k / 3) % 1
        nx, ny = hx + 60 * S + p * 260 * S, hy - p * 300 * S
        col = [(230, 90, 110), (90, 140, 220), (120, 180, 90)][k]
        paper(d, (nx - 18 * S, ny - 14 * S, nx + 18 * S, ny + 14 * S), col, "ellipse", sh=(3, 3))
        paper(d, (nx + 12 * S, ny - 70 * S, nx + 20 * S, ny), col, "rect", sh=(3, 3))


def walk(d, w, h, t, beat):
    for layer, (col, base, amp, speed) in enumerate([((250, 200, 150), 0.55, 50, 0.3),
                                                      ((230, 160, 110), 0.65, 40, 0.6),
                                                      ((200, 120, 90), 0.78, 30, 1.0)]):
        off = t * speed * w
        pts = [(x, h * base - amp * S * math.sin((x + off) / w * 2 * math.pi * 1.5 + layer)) for x in range(0, w + 40, 40)]
        paper(d, pts + [(w, h), (0, h)], col, sh=(0, -8))
    ground = h * 0.78
    for i, (x, sc, col) in enumerate([(0.42, 1.0, (70, 110, 170)), (0.56, 0.68, (230, 100, 90))]):
        cx = w * x
        sw = math.sin(t * 2 * math.pi * 6 + i) * 0.5  # 걸음 (장면당 6걸음)
        bob = abs(math.sin(t * 2 * math.pi * 6 + i)) * 8 * S
        L = 110 * S * sc
        top = ground - 2.4 * L - bob
        for s in (-1, 1):  # 다리
            a = s * sw
            paper(d, [(cx - 12 * S * sc, top + 1.4 * L), (cx + 12 * S * sc, top + 1.4 * L),
                      (cx + 12 * S * sc + L * math.sin(a), top + 1.4 * L + L * math.cos(a)),
                      (cx - 12 * S * sc + L * math.sin(a), top + 1.4 * L + L * math.cos(a))], (59, 58, 54), sh=(4, 4))
        paper(d, [(cx - 45 * S * sc, top + 1.45 * L), (cx + 45 * S * sc, top + 1.45 * L),
                  (cx + 30 * S * sc, top + 0.55 * L), (cx - 30 * S * sc, top + 0.55 * L)], col)  # 몸
        r = 0.32 * L
        paper(d, (cx - r, top + 0.5 * L - 2 * r, cx + r, top + 0.5 * L), (250, 225, 195), "ellipse")  # 머리
    # 맞잡은 손을 잇는 팔
    d.line([(w * 0.42 + 40 * S, ground - 1.3 * 110 * S), (w * 0.56 - 25 * S, ground - 0.95 * 110 * S)],
           fill=(250, 225, 195), width=14 * S)


def hands(d, w, h, t, beat):
    close = min(1, t * 2)
    gap = (1 - close) * 260 * S
    for s, col in ((-1, (250, 225, 195)), (1, (230, 190, 150))):
        cx = w / 2 + s * (80 * S + gap)  # 다 오면 손바닥이 겹쳐 맞잡힌다
        paper(d, [(cx + s * 520 * S, h * 0.62), (cx + s * 40 * S, h * 0.56), (cx + s * 40 * S, h * 0.70),
                  (cx + s * 520 * S, h * 0.76)], (140, 170, 220) if s < 0 else (240, 170, 120))  # 소매
        paper(d, (cx - 95 * S, h * 0.50, cx + 95 * S, h * 0.78), col, "ellipse")  # 손바닥
        for k in range(4):
            fx = cx - s * 70 * S
            fy = h * 0.53 + k * 34 * S
            paper(d, (fx - 45 * S, fy, fx + 45 * S, fy + 30 * S), col, "ellipse", sh=(3, 3))
    if close >= 1:
        r = (70 + 14 * beat) * S
        paper(d, heart(w / 2, h * 0.32, r), (230, 80, 100))
        for k in range(6):  # 반짝이
            a = k * math.pi / 3 + t * 2
            paper(d, star(w / 2 + 230 * S * math.cos(a), h * 0.32 + 140 * S * math.sin(a), 22 * S, 9 * S),
                  (255, 210, 90), sh=(3, 3))


MOTIFS = {"window_sun": window_sun, "bird": bird, "walk": walk, "hands": hands}


def lyric_strip(img, text, t, font):
    d = ImageDraw.Draw(img, "RGBA")
    w, h = img.size
    n = max(1, int(len(text) * min(1, t * 3)))  # 글자가 한 자씩 놓인다
    shown = text[:n]
    tw = d.textlength(text, font=font)
    x0, y0 = (w - tw) / 2 - 40 * S, h - 150 * S
    paper(d, [(x0, y0), (x0 + tw + 80 * S, y0 + 8 * S), (x0 + tw + 76 * S, y0 + 96 * S), (x0 + 4 * S, y0 + 90 * S)],
          (255, 252, 244), sh=(6, 8))
    d.text((x0 + 40 * S, y0 + 20 * S), shown, font=font, fill=(59, 58, 54))


def frame(plan, ana, grain, font, sec):
    w, h = plan["size"][0] * S, plan["size"][1] * S
    sc = next((s for s in plan["scenes"] if s["start"] <= sec < s["end"]), plan["scenes"][-1])
    t = (sec - sc["start"]) / (sc["end"] - sc["start"])
    last = max([b for b in ana["beats"] if b <= sec] or [0])
    beat = math.exp(-(sec - last) * 8)
    img = Image.new("RGB", (w, h), hexrgb(sc["bg"]))
    d = ImageDraw.Draw(img, "RGBA")
    MOTIFS[sc["motif"]](d, w, h, t, beat)
    lyric_strip(img, sc["lyric"], t, font)
    img = img.resize(tuple(plan["size"]), Image.LANCZOS)
    arr = np.asarray(img).astype(np.int16) + grain  # 종이 결
    edge = 0.35  # 장면 경계에서 종이색으로 살짝 접히듯 페이드
    k = min(1, (sec - sc["start"]) / edge, (sc["end"] - sec) / edge)
    if sc is plan["scenes"][0]:
        k = min(1, (sc["end"] - sec) / edge)
    pap = np.array(hexrgb(plan["palette"]["paper"]), np.int16)
    arr = (arr * k + pap * (1 - k)).clip(0, 255).astype(np.uint8)
    return arr


def main():
    work = sys.argv[1]
    plan = json.load(open(os.path.join(work, "장면계획.json"), encoding="utf-8"))
    ana = json.load(open(os.path.join(work, "분석.json"), encoding="utf-8"))
    W, H = plan["size"]
    fps, L = plan["fps"], plan["length"]
    grain = np.random.default_rng(1).integers(-6, 7, (H, W, 1)).astype(np.int16)
    font = ImageFont.truetype(FONT, 50 * S)
    os.makedirs(os.path.join(work, "out"), exist_ok=True)
    if "--sheet" in sys.argv:  # 자기 검수: 장면마다 2컷
        secs = [s["start"] + f * (s["end"] - s["start"]) for s in plan["scenes"] for f in (0.3, 0.8)]
        tiles = [Image.fromarray(frame(plan, ana, grain, font, x)).resize((W // 2, H // 2)) for x in secs]
        sheet = Image.new("RGB", (W, H * len(tiles) // 4), "white")
        for i, tl in enumerate(tiles):
            sheet.paste(tl, ((i % 2) * W // 2, (i // 2) * H // 2))
        p = os.path.join(work, "out", "검수시트.jpg")
        sheet.save(p, quality=85)
        print(p)
        return
    out = os.path.join(work, "out", "뮤비.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-i", os.path.join(work, "노래.wav"), "-t", str(L),
                           "-af", f"afade=t=out:st={L - 1.5}:d=1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                           "-crf", "23", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                           out], stdin=subprocess.PIPE)
    for i in range(int(L * fps)):
        ff.stdin.write(frame(plan, ana, grain, font, i / fps).tobytes())
    ff.stdin.close()
    ff.wait()
    print(out)


if __name__ == "__main__":
    main()
