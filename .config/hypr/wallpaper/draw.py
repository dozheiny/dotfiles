#!/usr/bin/env python3
"""Draws the wallpaper: a girl and her kitty watch a snowy night. draw.py OUT.png [WIDTH]"""
import math, random, sys
import cairo, numpy as np

W, H = 3840, 2160
MOON = (2560, 760)
out, width = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else W
k = width / W
surface = cairo.ImageSurface(cairo.FORMAT_RGB24, width, round(H * k))
c = cairo.Context(surface); c.scale(k, k)
rng = random.Random(7)


def rgb(code): return tuple(int(code[i:i + 2], 16) / 255 for i in (0, 2, 4))


def curve(points, start=True):
    """A smooth line through the points."""
    p = [points[0], *points, points[-1]]
    if start: c.move_to(*points[0])
    for a, b, d, e in zip(p, p[1:], p[2:], p[3:]):
        c.curve_to(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)


def snowflake(x, y, r, width, turn=.13):
    """Six arms with little branches."""
    c.save(); c.translate(x, y); c.rotate(turn); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(width); c.new_path()
    for i in range(6):
        c.save(); c.rotate(i * math.tau / 6); c.move_to(0, 0); c.line_to(0, -r)
        for at, long in ((.36, .20), (.60, .27), (.82, .15)):
            for s in (-1, 1): c.move_to(0, -r * at); c.line_to(s * r * long * .87, -r * (at + long * .5))
        c.restore()
    c.stroke(); c.restore()


# Sky
g = cairo.LinearGradient(0, 0, 0, 1650)
for at, code in ((0, "090c0e"), (.4, "10161a"), (.75, "1b272f"), (1, "2f424e")): g.add_color_stop_rgb(at, *rgb(code))
c.set_source(g); c.paint()
for _ in range(150):
    y = rng.uniform(0, 1000); c.set_source_rgba(*rgb("dfe9ee"), (1 - y / 1000) * rng.uniform(.1, .5)); c.arc(rng.uniform(0, W), y, rng.choice((1.6, 2, 2.6)), 0, math.tau); c.fill()

# The big snowflake hangs there like a moon
for radius, alpha in ((1300, .16), (620, .16)):
    g = cairo.RadialGradient(*MOON, 0, *MOON, radius)
    g.add_color_stop_rgba(0, *rgb("9cc3d5"), alpha); g.add_color_stop_rgba(.5, *rgb("9cc3d5"), alpha * .35); g.add_color_stop_rgba(1, *rgb("9cc3d5"), 0)
    c.set_source(g); c.paint()
c.set_source_rgb(*rgb("b4cedb")); snowflake(*MOON, 330, 22)


def ridge(points, top, middle, bottom, light=.0):
    """A snowy hill: bright where the snow catches the light, dark below."""
    low = min(p[1] for p in points)
    c.new_path(); curve(points); path = c.copy_path(); c.line_to(W + 50, H + 50); c.line_to(-50, H + 50); c.close_path()
    g = cairo.LinearGradient(0, low, 0, H)
    for at, code in ((0, top), (.42, middle), (1, bottom)): g.add_color_stop_rgb(at, *rgb(code))
    c.set_source(g); c.fill()
    g = cairo.LinearGradient(MOON[0] - 1900, 0, MOON[0] + 1900, 0)
    for at, al in ((0, light * .3), (.5, light), (1, light * .3)): g.add_color_stop_rgba(at, *rgb("dcebf1"), al)
    c.append_path(path); c.set_source(g); c.set_line_width(5); c.stroke()


def pine(x, y, h, code, snow):
    """A fir with snow on its branches."""
    for part, tone in ((0, code), (1, snow)):
        c.set_source_rgb(*rgb(tone))
        for i in range(4):
            top, w = y - h + i * h * .21, h * (.11 + i * .055); base = top + h * .34
            c.move_to(x, top)
            if part == 0: c.curve_to(x + w * .3, top + h * .16, x + w * .7, base - h * .04, x + w, base); c.curve_to(x + w * .4, base + h * .03, x - w * .4, base + h * .03, x - w, base); c.curve_to(x - w * .7, base - h * .04, x - w * .3, top + h * .16, x, top)
            else: c.curve_to(x + w * .3, top + h * .16, x + w * .7, base - h * .04, x + w, base); c.curve_to(x + w * .55, base - h * .05, x + w * .2, top + h * .15, x, top)
            c.fill()


def wood(points, spots, size, code, snow):
    for x in spots:
        a, b = next((p, q) for p, q in zip(points, points[1:]) if p[0] <= x <= q[0]); k_ = (x - a[0]) / (b[0] - a[0]); k_ = k_ * k_ * (3 - 2 * k_)
        pine(x, a[1] + (b[1] - a[1]) * k_ + 22, size * rng.uniform(.75, 1.25), code, snow)


far = [(-50, 1330), (420, 1250), (900, 1330), (1500, 1260), (2100, 1335), (2700, 1270), (3300, 1325), (3890, 1230)]
mid = [(-50, 1450), (600, 1500), (1250, 1430), (1950, 1520), (2600, 1455), (3250, 1530), (3890, 1430)]
near = [(-50, 1640), (700, 1570), (1500, 1660), (2300, 1615), (3050, 1690), (3890, 1590)]
wood(far, [rng.uniform(0, W) for _ in range(46)], 105, "22313a", "3d525f")
ridge(far, "4d6472", "2a3943", "1a242b", .30)
wood(mid, [rng.uniform(0, 700) for _ in range(12)] + [rng.uniform(1500, 2100) for _ in range(9)] + [rng.uniform(2900, W) for _ in range(16)], 200, "17222a", "4a616e")
ridge(mid, "5a7382", "273640", "151d23", .38)
wood(near, [90, 230, 400, 3120, 3290, 3440, 3610, 3760], 360, "10181d", "566e7c")
ridge(near, "6d8796", "24323b", "10171b", .45)


def blob(points): c.new_path(); curve(points); c.close_path(); c.fill()


def girl(detail):
    """Seen from behind, sitting, one arm on the ground, her head tilted towards her kitty."""
    blob([(-150, 12), (-146, -20), (-112, -44), (-70, -52), (-62, -100), (-74, -160), (-62, -192), (-24, -208), (24, -208), (62, -192),
          (72, -160), (60, -100), (70, -52), (112, -42), (140, -18), (146, 12)])                                # jacket and crossed legs
    blob([(44, -200), (76, -184), (104, -128), (124, -66), (138, 0), (112, 6), (98, -58), (76, -110), (50, -146)])      # right arm, leaning on it
    blob([(-44, -200), (-78, -182), (-98, -130), (-102, -84), (-84, -46), (-62, -54), (-76, -92), (-66, -140)])         # left arm in her lap
    if detail:
        c.set_source_rgb(*rgb("1c272e"))
        for y in (-150, -112, -76): c.move_to(-56, y); c.curve_to(-20, y + 12, 20, y + 12, 56, y); c.set_line_width(4); c.stroke()     # quilted seams
        c.set_source_rgb(*rgb("504945"))
    c.save(); c.translate(0, -214); c.rotate(.10)
    blob([(0, -152), (-44, -142), (-74, -104), (-78, -58), (-66, -18), (-62, 22), (-76, 58), (-50, 50), (-34, 74), (-14, 54), (4, 80),
          (22, 54), (42, 70), (52, 44), (76, 48), (64, 14), (68, -20), (78, -58), (74, -104), (44, -142)])      # hair to her shoulders
    if detail: c.set_source_rgb(*rgb("4a6b7d"))
    blob([(-80, -84), (-78, -118), (-48, -152), (0, -164), (48, -152), (78, -118), (80, -84), (0, -74)])         # woolly hat
    c.arc(0, -178, 24, 0, math.tau); c.fill()
    if detail:
        c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*rgb("6f6a5f"))
        for x, end in ((-40, 30), (-14, 40), (14, 42), (40, 28)): c.move_to(x * 1.3, -70); c.curve_to(x * 1.4, -40, x * 1.3, -10, x, end); c.stroke()
        c.set_source_rgb(*rgb("dcebf1")); blob([(-58, -146), (-30, -160), (0, -166), (34, -160), (60, -142), (30, -146), (0, -142), (-26, -148)])      # snow on her hat
        c.set_line_width(20); c.set_source_rgb(*rgb("5f8599")); c.move_to(-74, -86); c.curve_to(-30, -74, 30, -74, 74, -86); c.stroke()                 # its brim
    c.restore()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(30)
    if detail: c.set_source_rgb(*rgb("b4565c"))
    c.move_to(-58, -188); c.curve_to(-24, -170, 26, -170, 60, -190); c.stroke()                                  # her red scarf, one end in the wind
    c.set_line_width(24); c.move_to(-54, -186); c.curve_to(-96, -186, -112, -160, -168, -176); c.stroke()


def cat(detail):
    blob([(-60, 6), (-68, -36), (-52, -84), (-34, -116), (34, -116), (52, -84), (66, -36), (58, 6)])
    c.save(); c.translate(0, -140); c.scale(48, 40); c.arc(0, 0, 1, 0, math.tau); c.restore(); c.fill()
    for s in (-1, 1): c.move_to(s * 46, -146); c.line_to(s * 44, -208); c.line_to(s * 8, -172); c.close_path(); c.fill()


def tail(): curve([(44, -8), (96, -10), (120, -44), (108, -84), (124, -112)])


def figure(x, y, size, shape, stroke=None):
    """Dark, with the light of the star along the edge that faces it."""
    for dx, dy, code in ((5, -3, "cfe4ed"), (0, 0, "0d1215")):
        c.save(); c.translate(x + dx, y + dy); c.scale(size, size); c.set_source_rgb(*rgb(code)); c.new_path(); shape(code == "0d1215")
        if stroke: c.set_source_rgb(*rgb(code)); c.new_path(); stroke(); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.restore()


front = [(-50, 1800), (500, 1745), (1130, 1722), (1800, 1800), (2600, 1890), (3300, 1850), (3890, 1880)]
figure(1010, 1742, .95, girl); figure(1252, 1746, .78, cat, tail)
ridge(front, "8ba5b3", "1f2b33", "0c1114", .6)

# Falling snow: many small flakes, a few big soft ones close by
for _ in range(620):
    r = rng.choice((2.5, 3, 3.5, 4.5, 6)); c.set_source_rgba(*rgb("e4ebee"), rng.uniform(.2, .7)); c.arc(rng.uniform(0, W), rng.uniform(0, H), r, 0, math.tau); c.fill()
for _ in range(46):
    x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(12, 30); g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *rgb("e4ebee"), .34); g.add_color_stop_rgba(1, *rgb("e4ebee"), 0); c.set_source(g); c.arc(x, y, r, 0, math.tau); c.fill()

# Fine grain, so the gradients show no bands
surface.flush(); px = np.ndarray((surface.get_height(), width, 4), np.uint8, surface.get_data(), strides=(surface.get_stride(), 4, 1))
noise = np.random.default_rng(1).normal(0, 2.0, px.shape[:2])[..., None]
px[..., :3] = np.clip(px[..., :3] + noise + .5, 0, 255).astype(np.uint8); surface.mark_dirty()
surface.write_to_png(out)
