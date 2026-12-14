"""Put the tour film together as a HyperFrames project (earth-tour skill).

    python scripts/make_film.py --plan "Rome tour.plan.json" --frames "<render folder>" --times voice_times.json
                                --cards cards.json --out film

  --plan    written by make_tour.py (the stays and flights the render was made with)
  --frames  the folder Earth Studio rendered into (it holds footage/*.jpeg and ImagerySources.txt)
  --times   written by voice_times.py (every sentence's place in the voice file and in the film)
  --cards   one card per place, in tour order (templates/cards.example.json; photo paths relative to this file):
              kicker, title, chips [two short facts], a {photo, credit, text, focus}, b {...} (b may be left out)
              photo = an image file, credit = who made it and its licence, text = one sentence on the card,
              focus = 0..1, which height of the photo to keep when it is cut to 5:3 (0.5 = middle)
  --out     the project folder. KEEP ITS PATH IN ENGLISH LETTERS: HyperFrames 0.8.169 quits without a word
            under some Korean / comma folder names.
Then, inside --out:  npx --yes hyperframes@0.8.169 check  ->  snapshot  ->  render
The card design is the one tested on the Rome tour (2026-11-26): right of the building, photo + kicker + name +
two facts + one sentence, the second photo halfway, the photo's author and licence under it, the Google Earth
imagery providers bottom left for the whole film. Needs ffmpeg and Pillow.
"""
import argparse
import html
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(os.path.dirname(HERE), "templates")
HF = "hyperframes@0.8.169"
PHOTO_W, PHOTO_H = 1400, 840


def crop_photo(src, dst, focus=0.5):
    from PIL import Image
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w / h > 5 / 3:                       # too wide: keep the middle
        nw = round(h * 5 / 3)
        box = ((w - nw) // 2, 0, (w - nw) // 2 + nw, h)
    else:                                   # too tall: keep the band at `focus`
        nh = round(w * 3 / 5)
        top = min(max(0, round(focus * h - nh / 2)), h - nh)
        box = (0, top, w, top + nh)
    im.crop(box).resize((PHOTO_W, PHOTO_H), Image.LANCZOS).save(dst, quality=90)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise SystemExit(f"failed: {' '.join(cmd[:4])} ...\n{r.stderr[-1500:]}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--frames", required=True)
    ap.add_argument("--times", required=True)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    times = json.load(open(a.times, encoding="utf-8"))
    cards = json.load(open(a.cards, encoding="utf-8"))
    cards_dir = os.path.dirname(os.path.abspath(a.cards))      # photo paths in cards.json are relative to it
    places = plan["places"]
    if len(cards) != len(places):
        raise SystemExit(f"{len(cards)} cards for {len(places)} places")
    out = os.path.abspath(a.out)
    if any(ord(c) > 127 for c in out):
        print("   WARNING: the project path has non-English letters; HyperFrames may quit without a word there")
    for d in ("assets/footage", "assets/photos", "assets/voice", "assets/fonts", "compositions"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    for f in os.listdir(os.path.join(TEMPLATES, "fonts")):
        shutil.copy2(os.path.join(TEMPLATES, "fonts", f), os.path.join(out, "assets/fonts", f))
    seconds = plan["seconds"]

    # 1. the Earth Studio frames -> one video with a keyframe every second (HyperFrames seeks it frame by frame)
    footage_dir = os.path.join(a.frames, "footage")
    jpgs = sorted(f for f in os.listdir(footage_dir) if f.lower().endswith((".jpeg", ".jpg")))
    if len(jpgs) != plan["frames"]:
        raise SystemExit(f"{len(jpgs)} frames in {footage_dir}, the plan has {plan['frames']}: render the same .esp again")
    stem = jpgs[0].rsplit("_", 1)[0]
    ext = jpgs[0].rsplit(".", 1)[1]
    video = os.path.join(out, "assets/footage/tour.mp4")
    if not os.path.exists(video):
        print("   making the footage video (a few minutes) ...")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", "30", "-i",
             os.path.join(footage_dir, f"{stem}_%04d.{ext}"), "-c:v", "libx264", "-preset", "slow", "-crf", "16",
             "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", video])
    credit_file = os.path.join(a.frames, "ImagerySources.txt")
    providers = open(credit_file, encoding="utf-8").read().strip() if os.path.exists(credit_file) else ""

    # 2. one voice track: every sentence at its place on the film's clock
    lines = [l for s in times["sections"] for l in s["lines"]]
    parts, labels = [], []
    for i, l in enumerate(lines):
        s0, s1 = l["src"]
        ms = int(round(l["film"] * 1000))
        parts.append(f"[0:a]atrim={s0}:{s1},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                     f"afade=t=in:d=0.03,afade=t=out:st={max(0, s1 - s0 - 0.06):.3f}:d=0.06,adelay={ms}|{ms}[s{i}]")
        labels.append(f"[s{i}]")
    # a silent bed exactly as long as the film anchors the clock (amix: duration=first)
    graph = ";".join(parts) + ";[1:a]" + "".join(labels) + f"amix=inputs={len(lines) + 1}:duration=first:normalize=0[v]"
    gfile = os.path.join(out, "assets/voice/mix.txt")
    open(gfile, "w", encoding="utf-8").write(graph)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", times["voice"],
         "-f", "lavfi", "-t", f"{seconds:.3f}", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex_script", gfile,
         "-map", "[v]", "-ac", "2", "-ar", "48000", os.path.join(out, "assets/voice/voice.wav")])

    # 3. cards: photos cut to 5:3, one scene per place
    tpl = open(os.path.join(TEMPLATES, "card.html"), encoding="utf-8").read()
    place_secs = [s for s in times["sections"] if s["kind"] == "place"]
    hosts = []
    for i, (p, c, sec) in enumerate(zip(places, cards, place_secs), 1):
        pid, comp = f"p{i}", f"place{i}"
        card_in = p["card_in"]
        stay_end = p["stay"][1]
        out_t = (stay_end - 0.9 if i == len(places) else stay_end - 1.0) - card_in
        beat = next((l["film"] for l in sec["lines"] if l.get("beat_b")), None)
        beat_b = None if (beat is None or not c.get("b")) else round(beat - 0.3 - card_in, 2)
        imgs = {}
        for k in ("a", "b"):
            if c.get(k):
                dst = f"assets/photos/{pid}-{k}.jpg"
                src = c[k]["photo"] if os.path.isabs(c[k]["photo"]) else os.path.join(cards_dir, c[k]["photo"])
                crop_photo(src, os.path.join(out, dst), c[k].get("focus", 0.5))
                imgs[k] = dst
        imgs.setdefault("b", imgs["a"])
        esc = lambda s: html.escape(str(s))  # noqa: E731
        sub = {"P": pid, "COMP": comp, "IMG_A": imgs["a"], "IMG_B": imgs["b"],
               "CREDIT_A": esc(c["a"]["credit"]), "CREDIT_B": esc(c.get("b", c["a"])["credit"]),
               "KICKER": esc(c["kicker"]), "TITLE": esc(c["title"]),
               "CHIP1": esc(c["chips"][0]), "CHIP2": esc(c["chips"][1]),
               "TEXT_A": esc(c["a"]["text"]), "TEXT_B": esc(c.get("b", c["a"])["text"]),
               "BEAT_B": "null" if beat_b is None else f"{beat_b:.2f}", "OUT": f"{out_t:.2f}"}
        s = tpl
        for k, v in sub.items():
            s = s.replace("{{" + k + "}}", v)
        open(os.path.join(out, "compositions", f"{comp}.html"), "w", encoding="utf-8").write(s)
        hosts.append((comp, card_in, out_t + 0.5))
        print(f"   card {i} {c['title']}: {card_in:.1f}-{card_in + out_t + 0.35:.1f} s, second photo at "
              f"{'-' if beat_b is None else f'{card_in + beat_b:.1f} s'}")

    # 4. the root composition
    host_html = "\n".join(
        f'      <div id="{comp}" data-composition-id="{comp}" data-composition-src="compositions/{comp}.html" '
        f'data-start="{start:.2f}" data-duration="{dur:.2f}" data-track-index="{2 + i}" data-track-kind="graphics" '
        f'data-width="1920" data-height="1080" style="z-index: 3"></div>' for i, (comp, start, dur) in enumerate(hosts))
    index = open(os.path.join(TEMPLATES, "index.html"), encoding="utf-8").read()
    index = (index.replace("{{SECONDS}}", f"{seconds:.2f}").replace("{{HOSTS}}", host_html)
             .replace("{{PROVIDERS}}", html.escape(("Google Earth · " + providers) if providers else "Google Earth")))
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(index)
    for f in ("hyperframes.json", "package.json"):
        shutil.copy2(os.path.join(TEMPLATES, f), os.path.join(out, f))
    name = plan["name"]
    json.dump({"id": "earth-tour", "name": name}, open(os.path.join(out, "meta.json"), "w", encoding="utf-8"))
    print(f"built {out}: {seconds:.1f} s, {len(hosts)} cards, voice {len(lines)} sentences")
    print(f"next, in that folder: npx --yes {HF} check   ->   npx --yes {HF} snapshot   ->   npx --yes {HF} render -o renders/tour.mp4")


if __name__ == "__main__":
    main()
