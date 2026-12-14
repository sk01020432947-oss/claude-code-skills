"""Google Earth Studio camera path (.esp) for a city tour, from tour.json (earth-tour skill).

    python scripts/make_tour.py tour.json

tour.json (example: templates/tour.example.json):
  name    project name in Earth Studio and the start of every file name
  date    day for the sun, "YYYY-MM-DD" (local time 13:30 is used)
  fly     default seconds of each flight
  places  in visiting order, each:
            name    shown as the label in Earth Studio
            lat, lon
            ground  ground height above sea level (m)
            height  building height (m)
            size    longest side of the building (m)
            stay    seconds the camera stays there (the narration for it + a little; voice_times.py fills it in)
            fly     (optional) seconds of the flight TO this place
            distance, drift (optional) metres from the camera to the building; degrees it circles in the stay

The shot: from space straight down to the first place (12 s, tilting in from 8 s), then at every place a stay with
the building held on the left third line of the picture (room for photos and text on the right) and a very slow
orbit, then a flight to the next place. Writes next to tour.json:
  <name>.esp        import it in Earth Studio: File > Import > Earth Studio Project
  <name>.plan.json  frame numbers of every stay and flight (voice_times.py and make_film.py read it)
  <name> path.png   the path seen from above
and checks every frame with Earth Studio's own curve maths (es_engine.py). Only render a file that says OK.

Rules learnt the hard way (Rome tests, 2026-11-24..26):
  - values: longitude (lon+180)/360, latitude (lat+89.9999)/179.9998, altitude ((m+500)/65,117,981)^(1/15),
    heading/360, tilt/180, keyframe time = frame/duration; the default lens is 20 deg vertical
  - heading must stay inside 0..360 (below about -95 Earth Studio garbles that keyframe and every later one)
  - a keyframe on every frame freezes the Earth Studio tab: keyframes go only where the curve needs them
  - straight joins make the picture jolt at every keyframe: every keyframe gets curve handles along the planned slope
  - a handle time reach of exactly 1/3 makes Earth Studio stand still for a whole segment and then jump (its
    Cardano solver returns [0, 0, 0] when the cubic term is exactly 0): the reach is 0.33
"""
import argparse
import datetime
import functools
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from es_engine import engine_value  # noqa: E402

FPS = 30
W, H = 1920, 1080
FOV_V = 20.0
ALT_MIN, ALT_MAX = -500.0, 65117481.0
F_TILT0, F_ARRIVE = 240, 360          # descent 0-360 frames, tilting in from 240
SWING_END = 450                       # the swing round the first place settles here
SHIFT0, SHIFT1 = 330, 450             # the first place slides from the middle to the left third
DRIFT_IN, DRIFT_OUT = 150, 90         # the slow stay orbit speeds up / slows down over this many frames
LOS_TILT = 57.0                       # camera looks down at the building at this angle (0 = straight down)
ALT_AT_TILT0 = 2400.0                 # rough height above the first building when the tilt starts
X_LEFT = (W / 3 - W / 2) / (H / 2) * math.tan(math.radians(FOV_V / 2))   # left third line, in tan units
REACH = 0.33                          # handle time reach: NOT 1/3 (see above)
PX_PER_RAD = H / math.radians(FOV_V)


# ---------- small maths ----------
def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def smooth(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def smoother(x):
    x = clamp01(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def lerp(a, b, t):
    return a + (b - a) * t


def norm180(a):
    return (a + 180.0) % 360.0 - 180.0


def drift(f, a, b, ramp_in=DRIFT_IN, ramp_out=DRIFT_OUT):
    """0 -> 1 from frame a to b at an even speed that builds up and dies away (speed follows smoothstep)"""
    if ramp_in + ramp_out > b - a:
        k = (b - a) / (ramp_in + ramp_out)
        ramp_in, ramp_out = ramp_in * k, ramp_out * k
    total = b - a - (ramp_in + ramp_out) / 2

    def ramp(u):
        return u ** 3 - u ** 4 / 2
    if f <= a:
        return 0.0
    if f >= b:
        return 1.0
    if f < a + ramp_in:
        done = ramp_in * ramp((f - a) / ramp_in)
    elif f <= b - ramp_out:
        done = ramp_in / 2 + (f - a - ramp_in)
    else:
        done = total - ramp_out * ramp((b - f) / ramp_out)
    return done / total


def lon_rel(lon):
    return (lon + 180.0) / 360.0


def lat_rel(lat):
    return (lat + 89.9999) / 179.9998


def alt_rel(alt):
    return ((alt - ALT_MIN) / (ALT_MAX - ALT_MIN)) ** (1.0 / 15.0)


def rel_lon(v):
    return v * 360.0 - 180.0


def rel_lat(v):
    return v * 179.9998 - 89.9999


def rel_alt(v):
    return ALT_MIN + (ALT_MAX - ALT_MIN) * v ** 15


def look_from(cam, target):
    de, dn, du = target[0] - cam[0], target[1] - cam[1], target[2] - cam[2]
    return math.degrees(math.atan2(de, dn)), math.degrees(math.atan2(math.hypot(de, dn), -du))


def orbit_pos(target, dist, tilt, heading):
    t, h = math.radians(tilt), math.radians(heading)
    horiz = dist * math.sin(t)
    return (target[0] - horiz * math.sin(h), target[1] - horiz * math.cos(h), target[2] + dist * math.cos(t))


def off_centre(heading, tilt, xs):
    """turn a view looking straight at a point so the point sits xs (tan units, - = left) from the middle"""
    if xs == 0:
        return heading, tilt
    t = math.degrees(math.acos(min(1.0, math.cos(math.radians(tilt)) * math.hypot(1.0, xs))))
    return heading - math.degrees(math.atan2(xs, math.sin(math.radians(t)))), t


def unwrap(prev, ang):
    while ang - prev > 180:
        ang -= 360
    while ang - prev < -180:
        ang += 360
    return ang


# ---------- the tour ----------
class HeadingSpan(Exception):
    """the heading curve does not fit Earth Studio's 0..360 window"""


class Tour:
    def __init__(self, cfg, sides=None, h0=0.0):
        """sides: per place, which way the camera turns to leave (-1 default, +1 the other way);
        h0: heading while coming down from space (0 = north up). fit_tour() picks them so Earth Studio's 0..360
        heading holds the whole path."""
        self.cfg = cfg
        self.h0 = h0
        self.name = cfg["name"]
        ps = cfg["places"]
        if not ps:
            raise SystemExit("tour.json has no places")
        lat0, lon0 = ps[0]["lat"], ps[0]["lon"]
        a, e2 = 6378137.0, 6.69437999014e-3
        s = math.sin(math.radians(lat0))
        self.m_lat = math.pi / 180 * a * (1 - e2) / (1 - e2 * s * s) ** 1.5
        self.m_lon = math.pi / 180 * a / math.sqrt(1 - e2 * s * s) * math.cos(math.radians(lat0))
        self.lat0, self.lon0 = lat0, lon0
        self.places = []
        for p in ps:
            for k in ("name", "lat", "lon", "ground", "height", "size", "stay"):
                if k not in p:
                    raise SystemExit(f"place {p.get('name', '?')}: '{k}' is missing")
            e, n = self.to_enu(p["lat"], p["lon"])
            dist = p.get("distance") or min(900.0, max(280.0, 2.65 * p["size"]))
            self.places.append({**p, "aim": (e, n, p["ground"] + 0.45 * p["height"]), "dist": float(dist)})
        self.ground = max(p["ground"] for p in ps)
        # timeline (frames)
        f = F_ARRIVE
        self.stays, self.flights = [], []
        for i, p in enumerate(self.places):
            if i:
                fly = p.get("fly", cfg.get("fly", 8))
                if fly < 3:
                    raise SystemExit(f"flight to {p['name']}: at least 3 s")
                self.flights.append((f, f + round(fly * FPS)))
                f = self.flights[-1][1]
            least = (SWING_END - F_ARRIVE + DRIFT_OUT) / FPS if i == 0 else (DRIFT_IN + DRIFT_OUT) / FPS
            if p["stay"] < least:
                raise SystemExit(f"stay at {p['name']}: at least {least:.0f} s")
            self.stays.append((f, f + round(p["stay"] * FPS)))
            f = self.stays[-1][1]
        self.end = f
        self.must = sorted({F_TILT0, F_ARRIVE, self.end} | {x for s in self.stays for x in s} | {x for s in self.flights for x in s})
        # line-of-sight headings: arrive looking the way the flight went, leave turned toward the next place
        n = len(self.places)
        sides = sides or [-1] * n
        for i, p in enumerate(self.places):
            if i == 0:
                target = self.bearing(0, 1) + sides[0] * 66.0 if n > 1 else h0 + sides[0] * 90.0
                total = norm180(target - h0)
                d = math.copysign(min(abs(p.get("drift", 50.0)), abs(total) * 0.6), total) if abs(total) >= 40 else total
                p["h_in"], p["swing"], p["drift_deg"] = h0, total - d, d
                p["h_out"] = h0 + total
            else:
                p["h_in"] = norm180(self.bearing(i - 1, i) - 6.0)
                if i < n - 1:
                    d = max(-90.0, min(90.0, norm180(self.bearing(i, i + 1) + sides[i] * 66.0 - p["h_in"])))
                else:
                    d = sides[i] * abs(p.get("drift", 60.0))
                p["swing"], p["drift_deg"] = 0.0, d
                p["h_out"] = p["h_in"] + d
        p0 = self.places[0]
        self.v_arrive = alt_rel(p0["aim"][2] + p0["dist"])
        self.warp = self._fit_warp()

    def to_enu(self, lat, lon):
        return ((lon - self.lon0) * self.m_lon, (lat - self.lat0) * self.m_lat)

    def to_ll(self, e, n):
        return (self.lat0 + n / self.m_lat, self.lon0 + e / self.m_lon)

    def bearing(self, i, j):
        a, b = self.places[i]["aim"], self.places[j]["aim"]
        return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))

    def _warp(self, s, p):
        return smooth(1 - (1 - s) ** p)

    def _fit_warp(self):
        p0 = self.places[0]
        want = (1 - alt_rel(p0["aim"][2] + ALT_AT_TILT0)) / (1 - self.v_arrive)
        lo, hi = 1.0, 6.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if self._warp(F_TILT0 / F_ARRIVE, mid) < want:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def camera(self, f):
        """(e, n, alt, heading, tilt) at frame f"""
        p0 = self.places[0]
        s0, e0 = self.stays[0]
        if f <= e0:
            v = lerp(1.0, self.v_arrive, self._warp(f / F_ARRIVE, self.warp)) if f < F_ARRIVE else self.v_arrive
            dist = rel_alt(v) - p0["aim"][2]
            los_tilt = lerp(0.0, LOS_TILT, smoother((f - F_TILT0) / (F_ARRIVE - F_TILT0)))
            los_h = p0["h_in"] + p0["swing"] * smoother((f - F_TILT0) / (SWING_END - F_TILT0)) + p0["drift_deg"] * drift(f, F_TILT0 + 60, e0)
            e, n, u = orbit_pos(p0["aim"], dist, los_tilt, los_h)
            h, t = off_centre(los_h, los_tilt, X_LEFT * smoother((f - SHIFT0) / (SHIFT1 - SHIFT0)))
            return e, n, u, h, t
        for i, (a, b) in enumerate(self.flights):
            if a < f <= b:
                pa, pb = self.places[i], self.places[i + 1]
                s = smoother((f - a) / (b - a))
                ca = orbit_pos(pa["aim"], pa["dist"], LOS_TILT, pa["h_out"])
                cb = orbit_pos(pb["aim"], pb["dist"], LOS_TILT, pb["h_in"])
                bump = min(400.0, max(60.0, 0.1 * math.dist(pa["aim"][:2], pb["aim"][:2])))
                cam = (lerp(ca[0], cb[0], s), lerp(ca[1], cb[1], s), lerp(ca[2], cb[2], s) + bump * 4 * s * (1 - s))
                ls = smooth((f - a) / ((b - a) * 0.75))
                look = tuple(lerp(pa["aim"][k], pb["aim"][k], ls) for k in range(3))
                h, t = off_centre(*look_from(cam, look), X_LEFT)
                return cam[0], cam[1], cam[2], h, t
        for i, (a, b) in enumerate(self.stays[1:], 1):
            if a < f <= b:
                p = self.places[i]
                los_h = p["h_in"] + p["drift_deg"] * drift(f, a, b)
                e, n, u = orbit_pos(p["aim"], p["dist"], LOS_TILT, los_h)
                h, t = off_centre(los_h, LOS_TILT, X_LEFT)
                return e, n, u, h, t
        raise ValueError(f"frame {f} outside the tour")

    def planned(self):
        raw, pos, prev = [], [], None
        for f in range(self.end + 1):
            e, n, u, h, t = self.camera(f)
            h = h if prev is None else unwrap(prev, h)
            prev = h
            lat, lon = self.to_ll(e, n)
            raw.append([lon_rel(lon), lat_rel(lat), alt_rel(u), h, t / 180.0])
            pos.append((e, n, u))
        lo, hi = min(r[3] for r in raw), max(r[3] for r in raw)
        shift = 360.0 * math.ceil(-lo / 360.0 - 1e-9) if lo < 0 else 0.0
        if hi + shift > 360.0 + 1e-6:
            raise HeadingSpan(lo, hi)
        for r in raw:
            r[3] = (r[3] + shift) / 360.0
        return raw, pos

    def view_dist(self, alt, tilt_deg):
        return max(alt - self.ground, 30.0) / math.cos(math.radians(min(max(tilt_deg - FOV_V / 2, 0.0), 80.0)))


def fit_tour(cfg):
    """Earth Studio reads headings only inside 0..360, and a continuous path that crosses north (e.g. from WSW
    round to ENE) does not fit. The way the camera turns at each place and its heading on the way down are free
    choices, so try them (default first) until the whole path fits."""
    import itertools
    n = len(cfg["places"])
    combos = sorted(itertools.product((-1, 1), repeat=n), key=lambda c: sum(x > 0 for x in c))
    for h0 in (0.0, -90.0, 90.0, 180.0):
        for sides in combos:
            tour = Tour(cfg, list(sides), h0)
            try:
                raw, pos = tour.planned()
            except HeadingSpan:
                continue
            if (h0, sides) != (0.0, combos[0]):
                print(f"   (turned the other way at {[p['name'] for p, s in zip(tour.places, sides) if s > 0]}"
                      f"{', looking ' + str(int(h0)) + ' deg on the way down' if h0 else ''} so the heading fits 0..360)")
            return tour, raw, pos
    raise SystemExit("no way of turning keeps this path inside Earth Studio's 0..360 heading: "
                     "use fewer places or put them in a rounder order")


# ---------- Earth Studio curves ----------
def handle(slope, duration, side):
    k = slope * duration
    cos = 1.0 / math.hypot(1.0, k)
    influence = REACH / cos
    x = side * influence / 1.25
    return {"x": x, "y": x * k, "influence": influence, "type": "custom"}


def es_value(keys, duration, frame):
    """value Earth Studio shows at frame (Bezier model; es_engine.py is Earth Studio's own solver)"""
    times = [k["time"] * duration for k in keys]
    if frame <= times[0]:
        return keys[0]["value"]
    if frame >= times[-1]:
        return keys[-1]["value"]
    i = max(j for j, t in enumerate(times) if t <= frame)
    k0, k1, t0, t1 = keys[i], keys[i + 1], times[i], times[i + 1]
    seg = t1 - t0
    p = [(t0, k0["value"]), (t0, k0["value"]), (t1, k1["value"]), (t1, k1["value"])]
    for idx, kf, name in ((1, k0, "transitionOut"), (2, k1, "transitionIn")):
        h = kf.get(name)
        if h:
            n = math.hypot(h["x"], h["y"])
            if n > 0:
                reach = h.get("influence", abs(h["x"]) * 1.25)
                p[idx] = (p[idx][0] + reach * h["x"] / n * seg, p[idx][1] + reach * h["y"] / n * seg / duration)

    def bez(c, s):
        u = 1 - s
        return u ** 3 * c[0] + 3 * u * u * s * c[1] + 3 * u * s * s * c[2] + s ** 3 * c[3]
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if bez([q[0] for q in p], mid) < frame:
            lo = mid
        else:
            hi = mid
    return bez([q[1] for q in p], (lo + hi) / 2)


def slopes(raw, must):
    n = len(raw)
    s_in, s_out = [], []
    for f in range(n):
        if 0 < f < n - 1 and f not in must:
            c = [(raw[f + 1][a] - raw[f - 1][a]) / 2 for a in range(5)]
            s_in.append(c)
            s_out.append(c)
            continue
        s_out.append([(-3 * raw[f][a] + 4 * raw[f + 1][a] - raw[f + 2][a]) / 2 if f + 2 < n else 0.0 for a in range(5)])
        s_in.append([(3 * raw[f][a] - 4 * raw[f - 1][a] + raw[f - 2][a]) / 2 if f >= 2 else 0.0 for a in range(5)])
    return s_in, s_out


@functools.lru_cache(maxsize=None)
def _bezier_s(i, n):
    u, lo, hi = i / n, 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        w = 1 - mid
        if 3 * w * w * mid * REACH + 3 * w * mid * mid * (1 - REACH) + mid ** 3 < u:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _segment_value(v0, v1, m0, m1, a, b, f):
    h = b - a
    s = _bezier_s(f - a, h)
    w = 1 - s
    return w ** 3 * v0 + 3 * w * w * s * (v0 + m0 * REACH * h) + 3 * w * s * s * (v1 - m1 * REACH * h) + s ** 3 * v1


def pick_frames(tour, raw, pos, s_in, s_out, max_step=60, tol_px=0.1):
    """keyframes as far apart as the curve allows: within tol_px pixels per frame of the plan"""
    def ok(a, b):
        def cam(f):
            v = [_segment_value(raw[a][i], raw[b][i], s_out[a][i], s_in[b][i], a, b, f) for i in range(5)]
            e, n = tour.to_enu(rel_lat(v[1]), rel_lon(v[0]))
            return (e, n, rel_alt(v[2])), v[3] * 360.0, v[4] * 180.0
        prev = cam(a)
        for f in range(a, b):
            cur = cam(f + 1)
            dist = tour.view_dist(pos[f][2], raw[f][4] * 180.0)
            step_c = [c - p for c, p in zip(cur[0], prev[0])]
            step_p = [c - p for c, p in zip(pos[f + 1], pos[f])]
            if math.dist(step_c, step_p) / dist * PX_PER_RAD > tol_px or math.dist(cur[0], pos[f + 1]) / dist * PX_PER_RAD > 10 * tol_px:
                return False
            for i, scale in ((1, 360.0), (2, 180.0)):
                if math.radians(abs((cur[i] - prev[i]) - (raw[f + 1][i + 2] - raw[f][i + 2]) * scale)) * PX_PER_RAD > tol_px:
                    return False
                if math.radians(abs(cur[i] - raw[f + 1][i + 2] * scale)) * PX_PER_RAD > 10 * tol_px:
                    return False
            prev = cur
        return True
    frames, a = [0], 0
    while a < tour.end:
        stop = min(m for m in tour.must if m > a)
        b = min(a + max_step, stop)
        while b > a + 1 and not ok(a, b):
            b -= 1
        frames.append(b)
        a = b
    return frames


def curve(raw, s_in, s_out, frames, i, duration):
    keys = []
    for j, f in enumerate(frames):
        k = {"time": f / duration, "value": raw[f][i]}
        if j > 0:
            k["transitionIn"] = handle(s_in[f][i], duration, -1)
        if j < len(frames) - 1:
            k["transitionOut"] = handle(s_out[f][i], duration, +1)
        k["transitionLinked"] = False
        keys.append(k)
    return keys


# ---------- .esp ----------
def alt_value(rel):
    return {"maxValueRange": ALT_MAX, "minValueRange": ALT_MIN, "relative": rel, "logarithmic": True}


COLORS = ["#148fbc", "#e0592a", "#2f9e44", "#9c36b5", "#f08c00", "#1971c2"]


def build_esp(tour, keys):
    d = tour.end
    lons, lats, alts, rx, ry = keys
    p0 = tour.places[0]
    day = datetime.date.fromisoformat(tour.cfg.get("date", "2026-11-06"))
    utc_h = 13.5 - p0["lon"] / 15.0                  # about 13:30 local sun time
    utc = datetime.datetime(day.year, day.month, day.day, tzinfo=datetime.timezone.utc) + datetime.timedelta(hours=utc_h)
    utc_ms = int(utc.timestamp() * 1000)
    track = [{"name": p["name"], "color": COLORS[i % len(COLORS)], "visible": True,
              "position": {"type": "position", "attributes": [
                  {"type": "longitude", "value": {"relative": lon_rel(p["lon"])}},
                  {"type": "latitude", "value": {"relative": lat_rel(p["lat"])}},
                  {"type": "altitude", "value": alt_value(alt_rel(p["ground"] + p["height"]))}]},
              "isOrigin": False} for i, p in enumerate(tour.places)]
    scene = {
        "animationModel": {"roving": False, "logarithmic": True, "groupedPosition": True},
        "duration": d,
        "attributes": [
            {"type": "cameraGroup", "inTimeline": True, "attributes": [
                {"type": "cameraPositionGroup", "inTimeline": True, "attributes": [
                    {"type": "position", "inTimeline": True, "attributes": [
                        {"type": "longitude", "value": {"relative": lons[0]["value"]}, "keyframes": lons, "inTimeline": True},
                        {"type": "latitude", "value": {"relative": lats[0]["value"]}, "keyframes": lats, "inTimeline": True},
                        {"type": "altitude", "value": {"maxValueRange": ALT_MAX, "minValueRange": ALT_MIN, "logarithmic": True},
                         "keyframes": alts, "inTimeline": True}]}]},
                {"type": "cameraTargetEffect", "attributes": [
                    {"type": "enabled", "value": {"relative": 1}},
                    {"type": "poi", "attributes": [
                        {"type": "longitudePOI", "value": {"relative": lon_rel(p0["lon"])}, "keyframes": [{"time": 0, "value": lon_rel(p0["lon"])}]},
                        {"type": "latitudePOI", "value": {"relative": lat_rel(p0["lat"])}, "keyframes": [{"time": 0, "value": lat_rel(p0["lat"])}]},
                        {"type": "altitudePOI", "value": alt_value(alt_rel(p0["ground"])), "keyframes": [{"time": 0, "value": alt_rel(p0["ground"])}]}]},
                    {"type": "influence", "value": {"relative": 0}, "keyframes": [{"time": 0, "value": 0}]}]},
                {"type": "cameraRotationGroup", "inTimeline": True, "attributes": [
                    {"type": "rotationX", "value": {}, "keyframes": rx, "inTimeline": True},
                    {"type": "rotationY", "value": {}, "keyframes": ry, "inTimeline": True},
                    {"type": "rotationZ", "value": {}}]},
                {"type": "cameraLensGroup", "attributes": [
                    {"type": "fov", "value": {}}, {"type": "exposure", "value": {}},
                    {"type": "aperture", "value": {}}, {"type": "minFocusLength", "value": {}}]}]},
            {"type": "environmentGroup", "attributes": [
                {"type": "sunGroup", "attributes": [
                    {"type": "sunVisibility", "value": {}},
                    {"type": "worldTime", "value": {"maxValueRange": utc_ms + 86400000, "minValueRange": utc_ms - 86400000, "relative": 0.5}}]},
                {"type": "cloudGroup", "attributes": [
                    {"type": "cloudVisibility", "value": {}}, {"type": "cloudopacity", "value": {}},
                    {"type": "cloudheight", "value": {}},
                    {"type": "clouddate", "value": {"maxValueRange": 1793941200000, "minValueRange": 1775588040000, "relative": 0.00021576665816676801}}]},
                {"type": "starsPlanetsGroup", "attributes": [{"type": "starsEnabled", "value": {}}]},
                {"type": "seawaterGroup", "attributes": [{"type": "seawater", "value": {}}, {"type": "influence", "value": {"relative": 1}}]},
                {"type": "buildingsEnabled", "value": {}}]}],
        "cameraExport": {"trackPoints": track, "logarithmic": True, "modelVersion": 2},
    }
    return {"type": "quickstart", "modelVersion": 18,
            "settings": {"name": tour.name, "frameRate": FPS, "dimensions": {"width": W, "height": H}, "duration": d, "timeFormat": "frames"},
            "scenes": [scene], "playbackManager": {"range": {"start": 0, "end": d}}}


# ---------- checks ----------
def basis(h, t):
    h, t = math.radians(h), math.radians(t)
    f = (math.sin(t) * math.sin(h), math.sin(t) * math.cos(h), -math.cos(t))
    r = (math.cos(h), -math.sin(h), 0.0)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    return f, r, u


def project(cam, h, t, p):
    f, r, u = basis(h, t)
    d = [p[i] - cam[i] for i in range(3)]
    z = sum(a * b for a, b in zip(d, f))
    if z <= 0:
        return None
    tv = math.tan(math.radians(FOV_V / 2))
    x = sum(a * b for a, b in zip(d, r)) / z / (tv * W / H)
    y = sum(a * b for a, b in zip(d, u)) / z / tv
    return (W / 2 * (1 + x), H / 2 * (1 - y))


def check(tour, keys, raw, pos, png):
    d = tour.end
    names = ("longitude", "latitude", "altitude", "heading", "tilt")
    bad = []
    for name, ks in zip(names, keys):
        for f in range(d + 1):
            v, m = engine_value(ks, f / d), es_value(ks, d, f)
            if v is None or v != v:
                bad.append((name, f))
                continue
            if name == "longitude":
                diff, lim = abs(rel_lon(v) - rel_lon(m)) * tour.m_lon, 0.05
            elif name == "latitude":
                diff, lim = abs(rel_lat(v) - rel_lat(m)) * tour.m_lat, 0.05
            elif name == "altitude":
                diff, lim = abs(rel_alt(v) - rel_alt(m)), max(0.05, rel_alt(m) * 1e-6)
            else:
                diff, lim = abs(v - m) * (360 if name == "heading" else 180), 0.01
            if diff > lim:
                bad.append((name, f))
    pts = []
    for f in range(d + 1):
        lat, lon, alt = rel_lat(es_value(keys[1], d, f)), rel_lon(es_value(keys[0], d, f)), rel_alt(es_value(keys[2], d, f))
        e, n = tour.to_enu(lat, lon)
        pts.append((e, n, alt, es_value(keys[3], d, f) * 360, es_value(keys[4], d, f) * 180))
    worst_step = worst_pos = 0.0
    for f in range(d):
        dist = tour.view_dist(pos[f][2], raw[f][4] * 180)
        step_e = [b - a for a, b in zip(pts[f][:3], pts[f + 1][:3])]
        step_p = [b - a for a, b in zip(pos[f], pos[f + 1])]
        worst_step = max(worst_step, math.dist(step_e, step_p) / dist * PX_PER_RAD)
        worst_pos = max(worst_pos, math.dist(pts[f][:3], pos[f]) / dist * PX_PER_RAD)
    lowest = min(p[2] for p in pts) - tour.ground
    print(f"   path: lowest camera {lowest:.0f} m above the ground; against the plan at most {worst_step:.2f} px/frame, {worst_pos:.1f} px")
    for i, (p, (a, b)) in enumerate(zip(tour.places, tour.stays)):
        a = SHIFT1 if i == 0 else a
        spots = [project(pts[f][:3], pts[f][3], pts[f][4], p["aim"]) for f in range(a, b + 1)]
        xs = [s[0] for s in spots if s]
        ys = [s[1] for s in spots if s]
        where = f"x {min(xs):.0f}-{max(xs):.0f}, y {min(ys):.0f}-{max(ys):.0f}" if xs else "never on screen"
        print(f"   {p['name']}: from {a / FPS:.1f} s to {b / FPS:.1f} s on screen at {where} (left third line = x {W / 3:.0f}, middle = y {H / 2:.0f})")
    draw(tour, pts, png)
    if bad:
        runs = {}
        for name, f in bad:
            runs.setdefault(name, []).append(f)
        print("   PROBLEM: Earth Studio will not draw the planned path on these frames:",
              {k: (v[0], v[-1], len(v)) for k, v in runs.items()})
    else:
        print("   OK: Earth Studio's own curve maths draws the planned path on every frame")
    return not bad


def draw(tour, pts, png):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("   (no path picture: pip install pillow)")
        return
    sz, pad = 900, 60
    low = [(f, p) for f, p in enumerate(pts) if p[2] < 3000]
    es = [p[0] for _, p in low] + [q["aim"][0] for q in tour.places]
    ns = [p[1] for _, p in low] + [q["aim"][1] for q in tour.places]
    e0, e1, n0, n1 = min(es), max(es), min(ns), max(ns)
    sc = (sz - 2 * pad) / max(e1 - e0, n1 - n0, 1.0)
    im = Image.new("RGB", (sz, sz), (246, 242, 233))
    dr = ImageDraw.Draw(im)

    def xy(e, n):
        return (pad + (e - e0) * sc, sz - pad - (n - n0) * sc)
    flights = tour.flights
    for (f, a), (_, b) in zip(low, low[1:]):
        col = (220, 120, 30) if any(s < f <= e for s, e in flights) else (40, 110, 200)
        dr.line([xy(a[0], a[1]), xy(b[0], b[1])], fill=col, width=3)
    for f, p in low[::60]:
        x, y = xy(p[0], p[1])
        h = math.radians(p[3])
        dr.line([(x, y), (x + 22 * math.sin(h), y - 22 * math.cos(h))], fill=(120, 120, 120), width=1)
        dr.text((x + 4, y + 2), f"{f / FPS:.0f}s", fill=(90, 90, 90))
    for q in tour.places:
        x, y = xy(q["aim"][0], q["aim"][1])
        dr.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(200, 40, 40))
        dr.text((x + 10, y - 6), q["name"], fill=(20, 20, 20))
    bar = 500 * sc
    dr.line([(pad, sz - 25), (pad + bar, sz - 25)], fill=(0, 0, 0), width=3)
    dr.text((pad, sz - 45), "500 m (north up; blue = stays, orange = flights, grey ticks = where the camera looks)", fill=(0, 0, 0))
    im.save(png)
    print("   path picture:", png)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("tour", help="tour.json")
    a = ap.parse_args()
    cfg = json.load(open(a.tour, encoding="utf-8"))
    tour, raw, pos = fit_tour(cfg)
    s_in, s_out = slopes(raw, set(tour.must))
    frames = pick_frames(tour, raw, pos, s_in, s_out)
    keys = [curve(raw, s_in, s_out, frames, i, tour.end) for i in range(5)]
    folder = os.path.dirname(os.path.abspath(a.tour))
    base = os.path.join(folder, tour.name)
    with open(base + ".esp", "w", encoding="utf-8") as fh:
        json.dump(build_esp(tour, keys), fh, separators=(",", ":"))
    plan = {"name": tour.name, "fps": FPS, "frames": tour.end + 1, "seconds": tour.end / FPS,
            "descent_end": F_ARRIVE / FPS,
            "places": [{"name": p["name"], "stay": [a_ / FPS, b_ / FPS], "card_in": (SHIFT1 if i == 0 else a_ + FPS) / FPS}
                       for i, (p, (a_, b_)) in enumerate(zip(tour.places, tour.stays))],
            "flights": [[a_ / FPS, b_ / FPS] for a_, b_ in tour.flights]}
    with open(base + ".plan.json", "w", encoding="utf-8") as fh:
        json.dump(plan, fh, ensure_ascii=False, indent=1)
    print(f"wrote {base}.esp: {tour.end / FPS:.1f} s ({tour.end + 1} frames), {len(frames)} keyframes per attribute")
    for p, (s_, e_) in zip(plan["places"], tour.stays):
        print(f"   {p['name']}: stay {s_ / FPS:.1f}-{e_ / FPS:.1f} s, card from {p['card_in']:.1f} s")
    ok = check(tour, keys, raw, pos, base + " path.png")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
