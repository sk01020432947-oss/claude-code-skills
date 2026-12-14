"""Cut the tour narration into sentences and work out how long the camera stays at each place (earth-tour skill).

    python scripts/voice_times.py narration.txt voice.wav [--srt voice.srt] [--lead] [--tour tour.json --write]

narration.txt: one sentence per line, in sections:
    # intro                 said while the camera comes down from space (fits in 0-12 s)
    # place: Colosseum      said at that place (same order and names as tour.json)
    @                       (a line with only @) the card changes to its second picture before the next sentence
    # flight                said on the way to the next place
voice: the whole narration read in one go (wav or mp3).
  --srt  the subtitle file the voice tool exported with it (Vrew: subtitles .srt + audio .mp3); a sentence split into
         several cues is joined back by its letters. Without --srt the voice is cut at the longest pauses, so leave a
         clear pause after every sentence.
  --lead the voice file starts with one throwaway sentence (dropped)
Writes voice_times.json next to the voice file: every sentence's place in the voice file and in the film, and with
--write the stay and flight seconds go into tour.json (then run make_tour.py again).
Needs ffmpeg on PATH.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

DESCENT_END = 12.0       # make_tour.py: the first stay starts at 12 s ...
CARD1 = 15.0             # ... and its card comes in at 15 s (the building has slid to the left third)
CARD_N = 1.0             # later places: the card comes in 1 s after landing
TALK_AFTER_CARD = 0.4
GAP = 0.5                # between sentences in the film
TAIL_MID, TAIL_LAST = 1.5, 2.0
FLY_DEFAULT = 8.0


def read_script(path):
    secs, beat = [], False
    for raw in open(path, encoding="utf-8").read().split("\n"):
        s = raw.strip()
        if not s:
            continue
        if s.startswith("#"):
            head = s[1:].strip()
            kind, _, name = head.partition(":")
            secs.append({"kind": kind.strip().lower(), "name": name.strip(), "lines": []})
        elif s == "@" or s.startswith("@ "):
            beat = True
        else:
            if not secs:
                raise SystemExit("narration.txt must start with a '# intro' or '# place: ...' line")
            secs[-1]["lines"].append({"text": s, "beat_b": beat})
            beat = False
    return secs


def silences(wav):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "silencedetect=noise=-38dB:d=0.22",
                          "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    dur = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).group(3)) + \
        60 * int(re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).group(2)) + \
        3600 * int(re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).group(1))
    if len(ends) < len(starts):
        ends.append(dur)
    return list(zip(starts, ends)), dur


def cut_by_pauses(wav, n):
    sil, dur = silences(wav)
    head = sil[0][1] if sil and sil[0][0] <= 0.05 else 0.0
    tail = sil[-1][0] if sil and sil[-1][1] >= dur - 0.05 else dur
    inner = [s for s in sil if s[0] > head + 0.05 and s[1] < tail - 0.05]
    if len(inner) < n - 1:
        raise SystemExit(f"found only {len(inner) + 1} spoken pieces for {n} sentences: is there a pause after every sentence?")
    cuts = sorted(sorted(inner, key=lambda s: s[1] - s[0], reverse=True)[:n - 1])
    pieces, a = [], head
    for s0, s1 in cuts:
        pieces.append((max(0.0, a - 0.05), s0 + 0.08))
        a = s1
    pieces.append((max(0.0, a - 0.05), min(dur, tail + 0.08)))
    shortest = min(s1 - s0 for s0, s1 in cuts) if cuts else 0
    print(f"   cut at the {n - 1} longest pauses (shortest of them {shortest:.2f} s)")
    return pieces


def srt_cues(path):
    txt = open(path, encoding="utf-8-sig").read()
    cues = []
    for block in re.split(r"\n\s*\n", txt.strip()):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", block)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        text = block[m.end():].strip()
        cues.append((a, b, text))
    return cues


def hangul(s):
    return len(re.findall(r"[가-힣A-Za-z0-9]", s))


def cut_by_srt(path, texts):
    """merge subtitle cues into the script's sentences (a voice tool may split one sentence into several cues)"""
    cues = srt_cues(path)
    pieces, i = [], 0
    for t in texts:
        want, got, a = hangul(t), 0, None
        while i < len(cues) and (got < want * 0.8 or a is None):
            a = cues[i][0] if a is None else a
            got += hangul(cues[i][2])
            b = cues[i][1]
            i += 1
        if a is None:
            raise SystemExit("the subtitle file has fewer sentences than narration.txt")
        pieces.append((a, b))
    return pieces


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("voice")
    ap.add_argument("--srt")
    ap.add_argument("--lead", action="store_true")
    ap.add_argument("--tour")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    secs = read_script(a.script)
    lines = [l for s in secs for l in s["lines"]]
    n = len(lines) + (1 if a.lead and not a.srt else 0)
    pieces = cut_by_srt(a.srt, [l["text"] for l in lines]) if a.srt else cut_by_pauses(a.voice, n)
    if a.lead and not a.srt:
        pieces = pieces[1:]
    for l, (s0, s1) in zip(lines, pieces):
        l["src"] = [round(s0, 3), round(s1, 3)]
        l["dur"] = round(s1 - s0, 3)

    # lay the sentences on the film's clock and work out the stays
    places = [s for s in secs if s["kind"] == "place"]
    fly_default = FLY_DEFAULT
    tour = json.load(open(a.tour, encoding="utf-8")) if a.tour else None
    if tour:
        fly_default = tour.get("fly", FLY_DEFAULT)
        names = [p["name"] for p in tour["places"]]
        if [s["name"] for s in places] != names:
            raise SystemExit(f"places in narration.txt {[s['name'] for s in places]} differ from tour.json {names}")
    t, stays, flies, k, warn = 0.0, [], [], -1, []

    def lay(sec, start):
        tt = start
        for j, l in enumerate(sec["lines"]):
            if j:
                tt += GAP
            l["film"] = round(tt, 3)
            tt += l["dur"]
        return tt
    stay_start = DESCENT_END
    pending_flight = None
    for sec in secs:
        if sec["kind"] == "intro":
            end = lay(sec, 1.0)
            if end > DESCENT_END - 0.3:
                warn.append(f"the intro takes {end - 1:.1f} s: it must end by {DESCENT_END - 0.3:.1f} s (shorten it)")
        elif sec["kind"] == "place":
            k += 1
            if k == 0:
                talk = CARD1 + TALK_AFTER_CARD
            else:
                fly = fly_default
                if pending_flight is not None:
                    flen = sum(l["dur"] for l in pending_flight["lines"]) + GAP * (len(pending_flight["lines"]) - 1)
                    fly = max(fly_default, math.ceil((flen - 1.0 + 0.8) * 2) / 2)
                flies.append(fly)
                if pending_flight is not None:
                    lay(pending_flight, stay_start - 1.0)
                stay_start += fly
                talk = stay_start + CARD_N + TALK_AFTER_CARD
            end = lay(sec, talk)
            last = k == len(places) - 1
            stay = math.ceil((end + (TAIL_LAST if last else TAIL_MID) - stay_start) * 2) / 2
            stays.append(stay)
            stay_start += stay
            pending_flight = None
        elif sec["kind"] == "flight":
            pending_flight = sec
        else:
            raise SystemExit(f"unknown section '# {sec['kind']}' (use intro, place: <name>, flight)")
    film_end = stay_start
    out = {"voice": os.path.abspath(a.voice), "film_seconds": film_end,
           "stays": stays, "flights": flies,
           "sections": [{"kind": s["kind"], "name": s["name"], "lines": s["lines"]} for s in secs]}
    path = os.path.join(os.path.dirname(os.path.abspath(a.voice)), "voice_times.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for s in secs:
        print(f"   {s['kind']}{(': ' + s['name']) if s['name'] else ''}: "
              + ", ".join(f"{l['film']:.1f}s+{l['dur']:.1f}" for l in s["lines"]))
    print(f"stays {stays} s, flights {flies} s, film {film_end:.1f} s -> {path}")
    for w in warn:
        print("   WARNING:", w)
    if tour and a.write:
        for p, st in zip(tour["places"], stays):
            p["stay"] = st
        for p, fl in zip(tour["places"][1:], flies):
            p["fly"] = fl
        with open(a.tour, "w", encoding="utf-8") as fh:
            json.dump(tour, fh, ensure_ascii=False, indent=1)
        print("   wrote the stays and flights into", a.tour, "- now run make_tour.py again")


if __name__ == "__main__":
    main()
