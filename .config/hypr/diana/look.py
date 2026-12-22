"""Draws Diana with cairo. Original chibi fan art; feet at 0,0 and about 170 px tall."""
import math, random, time
import cairo

CYAN, NAVY, WHITE = (.35, .85, 1), (.09, .12, .24), (.93, .95, .98)
HAIR = [(.97, .92, .76), (.88, .80, .60), (.70, .60, .41)]        # ash blonde: light, middle, shade
SKIN, SKIN_D, BLUSH = (1, .90, .84), (.93, .75, .68), (.96, .55, .52)
BLUE = [(.30, .50, 1), (.12, .28, .90), (.06, .14, .58)]           # quilted jacket
DARK = (.17, .15, .20)
IRIS, RIM = ((.80, .88, .82), (.36, .50, .48)), (.20, .28, .30)      # soft grey-green: center, edge, outline


def oval(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def fill(c, color, alpha=1):
    c.set_source_rgba(*color, alpha); c.fill()


def line(c, color, width, alpha=1):
    c.set_source_rgba(*color, alpha); c.set_line_width(width); c.stroke()


def shade(kind, points, *stops):
    g = cairo.LinearGradient(*points) if kind == "line" else cairo.RadialGradient(*points)
    for at, color, *alpha in stops: g.add_color_stop_rgba(at, *color, *(alpha or [1]))
    return g


def path(c, start, *curves, close=True):
    c.move_to(*start)
    for v in curves: c.curve_to(*v) if len(v) == 6 else c.line_to(*v)
    if close: c.close_path()


def spark(c, rng, x1, y1, x2, y2):
    """A little lightning bolt."""
    pts = [(x1 + (x2 - x1) * i / 6 + rng.uniform(-5, 5) * (0 < i < 6), y1 + (y2 - y1) * i / 6 + rng.uniform(-5, 5) * (0 < i < 6)) for i in range(7)]
    for width, color, alpha in ((4, CYAN, .3), (1.3, (.85, .97, 1), .95)):
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; line(c, color, width, alpha)


def feet(c, power):
    # She charges through the floor, so it glows where she stands
    c.save(); c.translate(0, -2); c.scale(1, .2)
    c.set_source(shade("round", (0, 0, 4, 0, 0, 46), (0, CYAN, .55 * power), (1, CYAN, 0))); c.arc(0, 0, 46, 0, 7); c.fill()
    c.restore()
    oval(c, 0, -2, 33, 5.5); line(c, CYAN, 1.2, .5 * power + .1)
    for s in (-1, 1):
        path(c, (s * 5, -30), (s * 5.5, -18, s * 6, -12, s * 6, -6), (s * 15, -6), (s * 15, -14, s * 16.5, -20, s * 16, -30))
        c.set_source(shade("line", (s * 5, 0, s * 16, 0), (0, SKIN_D), (.45, SKIN), (1, SKIN))); c.fill()
        path(c, (s * 5, -8), (s * 3, -1, s * 6, 0, s * 11, 0), (s * 20, 0, s * 20, -5, s * 15, -9)); fill(c, SKIN)
        for t in range(3): c.move_to(s * (9 + t * 3), -.6); c.line_to(s * (9 + t * 3), -2.8); line(c, SKIN_D, .8)


def back_hair(c, lift):
    path(c, (-30, -128), (-52, -112, -50 - lift, -76, -51 - lift, -50), (-52 - lift, -36, -47 - lift, -26, -50 - lift, -19 - lift),
         (-44, -19, -41, -17, -39, -11), (-36, -17, -33, -18, -29, -9), (-24, -17, -18, -19, -12, -16), (-4, -21, 6, -20, 13, -15), (19, -18, 24, -18, 28, -10),
         (32, -18, 36, -17, 41, -12), (43, -18, 46, -20, 51 + lift, -21 - lift), (47 + lift, -28, 53 + lift, -38, 51 + lift, -52), (50 + lift, -78, 52, -112, 30, -128))
    c.set_source(shade("line", (0, -130, 0, -14), (0, HAIR[1]), (.5, HAIR[2]), (1, HAIR[1]))); c.fill()
    for i in range(-5, 6):
        if abs(i) < 3: continue
        c.move_to(i * 6, -118); c.curve_to(i * 10, -90, i * (9 + lift / 8), -50, i * (8.4 + lift / 8), -20); line(c, HAIR[0], .9, .45)


def jacket(c):
    body = ((-19, -82), (-31, -74, -34, -46, -33, -29), (-20, -22, 20, -22, 33, -29), (34, -46, 31, -74, 19, -82))
    path(c, *body); c.set_source(shade("line", (-34, 0, 34, 0), (0, BLUE[2]), (.3, BLUE[1]), (.5, BLUE[0]), (.72, BLUE[1]), (1, BLUE[2]))); c.fill()
    c.save(); path(c, *body); c.clip()
    for y in (-66, -54, -42):                                        # quilting: a soft fold, then its seam
        c.move_to(-36, y + 3); c.curve_to(-14, y + 8, 14, y + 8, 36, y + 3); line(c, (.6, .75, 1), 3, .28)
        c.move_to(-36, y); c.curve_to(-14, y + 5, 14, y + 5, 36, y); line(c, BLUE[2], 1.4, .9)
    c.move_to(-36, -28); c.curve_to(-20, -20, 20, -20, 36, -28); line(c, NAVY, 7)
    c.move_to(-36, -32); c.curve_to(-20, -24, 20, -24, 36, -32); line(c, WHITE, 1.1, .9)
    c.restore()
    c.move_to(0, -80); c.line_to(0, -25); line(c, NAVY, 3.4); c.move_to(0, -80); c.line_to(0, -25)
    c.set_dash([1.4, 1.4]); line(c, WHITE, 1.4, .85); c.set_dash([])
    # name patch and pocket
    c.rectangle(7, -69, 14, 7); fill(c, WHITE); c.rectangle(8.5, -67.5, 3, 4); fill(c, (.95, .45, .15))
    for i in range(2): c.rectangle(13, -67.3 + i * 2.4, 6.5, 1.1); fill(c, NAVY)
    c.move_to(-23, -44); c.line_to(-11, -41.5); line(c, NAVY, 2.2)


def arm(c, s, x, y, hand=True):
    def sleeve(): c.move_to(s * 22, -73); c.curve_to(s * 33, -68, x + s * 2, y + (6 if y > -70 else -2), x, y)
    sleeve(); line(c, BLUE[2], 17.5); sleeve(); line(c, BLUE[1], 14.5)
    c.save(); c.translate(-s * 1.5, -2); sleeve(); line(c, BLUE[0], 6, .75); c.restore()
    dx, dy = x - s * 22, y + 73; n = math.hypot(dx, dy) or 1; ux, uy = dx / n, dy / n
    for t in (.42, .68):                                             # sleeve quilting
        px, py = s * 22 + dx * t + s * 3 * (1 - t), -73 + dy * t + 1
        c.move_to(px - uy * 7.5, py + ux * 7.5); c.line_to(px + uy * 7.5, py - ux * 7.5); line(c, BLUE[2], 1.3, .85)
    if hand:
        oval(c, x + ux * 9, y + uy * 9, 5, 5); fill(c, SKIN)
        for k in (-1, 0, 1):
            c.move_to(x + ux * 10 - uy * k * 3, y + uy * 10 + ux * k * 3); c.line_to(x + ux * 15 - uy * k * 4, y + uy * 15 + ux * k * 4); line(c, SKIN, 3)
    c.move_to(x - uy * 7 + ux * 4, y + ux * 7 + uy * 4); c.line_to(x + uy * 7 + ux * 4, y - ux * 7 + uy * 4); line(c, NAVY, 5.5)


def collar(c):
    path(c, (-21, -79), (-24, -90, -18, -95, -12, -94), (-4, -88, 4, -88, 12, -94), (18, -95, 24, -90, 21, -79), (8, -71, -8, -71, -21, -79))
    c.set_source(shade("line", (0, -95, 0, -72), (0, (.20, .25, .42)), (1, NAVY))); c.fill()
    for s in (-1, 1): c.move_to(s * 20, -82); c.curve_to(s * 12, -76, s * 5, -75, s * 1, -74); line(c, BLUE[0], 1.2, .8)


def face(c, mood, closed):
    path(c, (-31, -118), (-33, -98, -22, -83, 0, -80), (22, -83, 33, -98, 31, -118), (28, -152, -28, -152, -31, -118))
    c.set_source(shade("round", (-4, -112, 6, 0, -110, 40), (0, (1, .94, .89)), (.75, SKIN), (1, SKIN_D))); c.fill()
    for s in (-1, 1):
        oval(c, s * 20, -96, 7, 4); c.set_source(shade("round", (s * 20, -96, 0, s * 20, -96, 7), (0, BLUSH, .55), (1, BLUSH, 0))); c.fill()
        x, y = s * 13.5, -107
        # eyebrows
        lift = {"panic": -4, "happy": -1.5, "hack": 1.5}.get(mood, 0)
        c.move_to(s * 7, -120 + lift + (2 if mood == "hack" else 0)); c.curve_to(s * 12, -123 + lift, s * 17, -122 + lift, s * 21, -119 + lift - (2 if mood == "hack" else 0))
        line(c, HAIR[2], 1.7, .9)
        if mood == "happy" or closed or mood == "sleepy":
            up = mood == "happy"
            c.new_sub_path(); c.arc(x, y + (4 if up else -3), 7.5, *((math.pi * 1.12, math.pi * 1.88) if up else (math.pi * .14, math.pi * .86))); line(c, DARK, 2.3)
            if not up:
                for k in (-1, 0, 1): c.move_to(x + k * 5, y + 4 - abs(k)); c.line_to(x + k * 6.5, y + 6.5 - abs(k)); line(c, DARK, 1)
            continue
        wide = 1.12 if mood == "panic" else 1
        c.save(); oval(c, x, y, 7.8 * wide, 9 * wide); c.clip()
        c.rectangle(x - 12, y - 12, 24, 24); fill(c, (1, 1, 1))
        r = 3.6 if mood == "panic" else 6.0
        inner, outer = ((.75, 1, 1), (.05, .62, .95)) if mood == "hack" else IRIS
        c.set_source(shade("round", (x, y + 4, .5, x, y + .5, r + 1.6), (0, inner), (1, outer))); c.arc(x, y + .5, r + 1.2, 0, 7); c.fill()
        c.arc(x, y + .5, r + 1.2, 0, 7); line(c, RIM, 1)
        oval(c, x, y + .5, r * .42, r * .52); fill(c, (.02, .08, .12))
        if mood == "hack":                                           # a scanning ring inside the iris
            c.new_sub_path(); c.arc(x, y + .5, r * .75, time.time() * 4, time.time() * 4 + 4.2); line(c, WHITE, 1)
        c.rectangle(x - 12, y - 12, 24, 5.5); fill(c, (.4, .45, .6), .25)
        c.restore()
        oval(c, x - 2.4, y - 3, 2.2, 2.7); fill(c, (1, 1, 1)); oval(c, x + 2.6, y + 4, 1.2, 1.3); fill(c, (1, 1, 1), .85)
        # upper lashes
        c.move_to(x - s * 8 * wide, y - 2); c.curve_to(x - s * 5, y - 11 * wide, x + s * 5, y - 11 * wide, x + s * 9 * wide, y - 1.5); line(c, DARK, 1.9)
        c.move_to(x + s * 7.6, y - 4.6); c.line_to(x + s * 9.6, y - 6.2); line(c, DARK, 1)
        c.move_to(x - s * 3, y + 9); c.curve_to(x, y + 10, x + s * 3, y + 9.6, x + s * 6, y + 7); line(c, SKIN_D, 1)
    c.move_to(-1, -98.5); c.curve_to(0, -97.2, 1.5, -97.4, 2, -98.6); line(c, SKIN_D, 1.4)      # nose
    lips = (.80, .38, .38)
    if mood in ("happy", "hack"):
        path(c, (-6.5, -93), (-3, -91.5, 3, -91.5, 6.5, -93), (5, -84.5, -5, -84.5, -6.5, -93)); fill(c, (.62, .2, .24))
        path(c, (-5.2, -92.4), (-2, -91.2, 2, -91.2, 5.2, -92.4), (4, -90, -4, -90, -5.2, -92.4)); fill(c, (1, 1, 1))
    elif mood == "panic": oval(c, 0, -89, 3.6, 4.6); fill(c, (.62, .2, .24))
    else: c.move_to(-5, -91.5); c.curve_to(-2, -88.5, 2, -88.5, 5, -91.5); line(c, lips, 1.7)


def front_hair(c, lift):
    # Parted on one side, no fringe: two long curtains that fall in front of the jacket
    tone = shade("line", (0, -152, 0, -38), (0, HAIR[1]), (.2, HAIR[0]), (.45, HAIR[1]), (1, HAIR[1]))
    path(c, (9, -147), (-14, -157, -40, -146, -41, -116), (-44, -92, -47 - lift, -66, -40 - lift, -36), (-36, -44, -34, -44, -31, -34),
         (-27, -52, -25, -72, -28, -90), (-30, -108, -20, -124, 8, -137), (9, -147)); c.set_source(tone); c.fill()
    path(c, (7, -147), (32, -155, 43, -138, 41, -114), (44, -92, 47 + lift, -66, 40 + lift, -38), (36, -46, 33, -44, 31, -36),
         (28, -54, 25, -74, 28, -92), (30, -110, 22, -128, 8, -137), (7, -147)); c.set_source(tone); c.fill()
    for i, (x, y) in enumerate(((-33, -112), (-36.5, -106), (-39, -110), (-30, -118))):
        c.move_to(4 - i, -146); c.curve_to(-20 - i * 2, -142, x, -130, x, y); c.curve_to(x - 1, -84, x - 2 - lift, -66, x - lift * .8 + 1, -48); line(c, HAIR[2], .9, .5)
    for i, (x, y) in enumerate(((33, -112), (36.5, -106), (39, -112))):
        c.move_to(10 + i, -146); c.curve_to(24 + i * 2, -142, x, -130, x, y); c.curve_to(x + 1, -84, x + 2 + lift, -66, x + lift * .8 - 1, -50); line(c, HAIR[2], .9, .5)
    c.move_to(-33, -128); c.curve_to(-26, -139, -14, -144, -3, -144); line(c, (1, .99, .93), 3.2, .6)    # shine
    c.move_to(21, -143); c.curve_to(29, -139, 33, -132, 35, -125); line(c, (1, .99, .93), 2.6, .5)
    for s in (-1, 1):                                                # loose strands
        c.move_to(s * 40, -118); c.curve_to(s * 46, -112, s * 47, -100, s * (50 + lift), -92); line(c, HAIR[1], 1, .9)


def draw(c, mood="calm", eyes_closed=False, bob=0.0, wave=0.0):
    """Moods: calm happy hack panic sleepy think"""
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    hack = mood == "hack"; lift = 5 + 2 * math.sin(time.time() * 3) if hack else 0
    feet(c, 1 if hack else .45); c.translate(0, bob)
    back_hair(c, lift); jacket(c)
    if mood == "panic": arm(c, -1, -47, -84); arm(c, 1, 47, -84)
    elif not hack:
        arm(c, -1, -33, -47)
        if mood != "think": arm(c, 1, 33 + 16 * wave, -47 - 40 * wave)
    collar(c); face(c, "calm" if mood == "think" else mood, eyes_closed); front_hair(c, lift)
    if mood == "think": arm(c, 1, 23, -78)
    if hack:
        arm(c, -1, -27, -52); arm(c, 1, 27, -52)
        rng = random.Random(int(time.time() * 10))
        for x in range(4):                                           # her hacking grid
            for y in range(3):
                c.rectangle(-17 + x * 8.8, -62 + y * 8.8, 7.4, 7.4); fill(c, CYAN, rng.choice((.18, .3, .75)))
        c.rectangle(-19.5, -64.5, 39, 30); line(c, (.8, .97, 1), 1, .9)
        spark(c, rng, -34, -44, -19, -50); spark(c, rng, 34, -44, 19, -50)
        side = rng.choice((-1, 1))
        if rng.random() < .5: spark(c, rng, side * 48, -100, side * 56, -40)
    c.restore()
