"""Earth Studio's own keyframe evaluation, ported line by line from lib_compiled__ko.js (read 2026-11-25):
KeyframeSegment.getValueAt -> Math.getCubicPointAt -> computeIntersections -> cubicRoots (Cardano).
JS returns NaN / Infinity where Python would raise, so the helpers below do the same."""
import math

NAN = float("nan")


def _div(a, b):
    if b == 0:
        if a == 0 or a != a:
            return NAN
        return math.copysign(math.inf, a) * (math.copysign(1, b))
    return a / b


def _sqrt(x):
    return math.sqrt(x) if x >= 0 else NAN


def _acos(x):
    return math.acos(x) if -1 <= x <= 1 else NAN


def _pow(x, p):
    try:
        return x ** p
    except (OverflowError, ZeroDivisionError):
        return math.inf
    except ValueError:
        return NAN


def _sgn(a):
    return -1 if a < 0 else 1


def _sort_special(a):
    while True:
        moved = False
        for d in range(len(a) - 1):
            if (a[d + 1] >= 0 and a[d] > a[d + 1]) or (a[d] < 0 and a[d + 1] >= 0):
                moved = True
                a[d], a[d + 1] = a[d + 1], a[d]
        if not moved:
            return a


def cubic_roots(k):
    b = k[0]
    if b == 0:
        return [0, 0, 0]
    c = k[1] / b
    d = k[2] / b
    e = (3 * d - _pow(c, 2)) / 9
    b = (9 * c * d - k[3] / b * 27 - 2 * _pow(c, 3)) / 54
    d = _pow(e, 3) + _pow(b, 2)
    a = [0.0, 0.0, 0.0]
    if d >= 0:
        sq = _sqrt(d)
        s = _sgn(b + sq) * _pow(abs(b + sq), 1 / 3)
        t = _sgn(b - sq) * _pow(abs(b - sq), 1 / 3)
        a[0] = -c / 3 + (s + t)
        a[1] = -c / 3 - (s + t) / 2
        a[2] = -c / 3 - (s + t) / 2
        im = abs(math.sqrt(3) * (s - t) / 2)
        if im != 0:
            a[1] = -1
            a[2] = -1
    else:
        th = _acos(_div(b, _sqrt(-_pow(e, 3))))
        r = 2 * _sqrt(-e)
        a[0] = r * math.cos(th / 3) - c / 3 if th == th else NAN
        a[1] = r * math.cos((th + 2 * math.pi) / 3) - c / 3 if th == th else NAN
        a[2] = r * math.cos((th + 4 * math.pi) / 3) - c / 3 if th == th else NAN
    for i in range(3):
        if a[i] < 0 or a[i] > 1:
            a[i] = -1
    return _sort_special(a)


def _coeffs(a, b, c, d):
    return [-a + 3 * b + -3 * c + d, 3 * a - 6 * b + 3 * c, -3 * a + 3 * b, a]


def compute_intersections(px, py, lx, ly):
    out = []
    f = ly[1] - ly[0]
    g = lx[0] - lx[1]
    h = lx[0] * (ly[0] - ly[1]) + ly[0] * (lx[1] - lx[0])
    ax, by = _coeffs(*px), _coeffs(*py)
    k = [f * ax[0] + g * by[0], f * ax[1] + g * by[1], f * ax[2] + g * by[2], f * ax[3] + g * by[3] + h]
    for s in cubic_roots(k):
        x = ax[0] * s * s * s + ax[1] * s * s + ax[2] * s + ax[3]
        y = by[0] * s * s * s + by[1] * s * s + by[2] * s + by[3]
        # the JS line-parameter check m is always NaN for the vertical line used here, so only s is checked
        if s < 0 or s > 1:
            continue
        out.append((x, y))
    return out


def get_cubic_point_at(p0, p1, p2, p3, t):
    xs = [p0[0], p1[0], p2[0], p3[0]]
    ys = [p0[1], p1[1], p2[1], p3[1]]
    for i in range(1, 4):
        if abs(ys[i] - ys[0]) < 1e-15:
            ys[i] = ys[0]
    pts = compute_intersections(xs, ys, [t, t], [min(ys), max(ys)])
    return pts[0] if pts else None


def _control(h, d):
    """getCustomControlPointValue(d, d, side): direction atan2(y, x), length influence * d"""
    if not h:
        return (0.0, 0.0)
    ang = math.atan2(h["y"], h["x"])
    a = h["influence"] * d
    return (math.cos(ang) * a, math.sin(ang) * a)


def engine_value(keys, t):
    """value at relative time t (frame / duration); None where Earth Studio finds no point"""
    if t <= keys[0]["time"]:
        return keys[0]["value"]
    if t >= keys[-1]["time"]:
        return keys[-1]["value"]
    i = max(j for j, k in enumerate(keys) if k["time"] <= t)
    left, right = keys[i], keys[i + 1]
    if t <= left["time"] + 1e-5:
        return left["value"]
    if t >= right["time"] - 1e-5:
        return right["value"]
    b = (left["time"], left["value"])
    c = (right["time"], right["value"])
    d = c[0] - b[0]
    e = _control(left.get("transitionOut"), d)
    dd = _control(right.get("transitionIn"), d)
    p = get_cubic_point_at(b, (b[0] + e[0], b[1] + e[1]), (c[0] + dd[0], c[1] + dd[1]), c, t)
    return None if p is None else p[1]
