"""Diana's kitty: a small hologram. Original art; paws at 0,0 and about 62 px tall."""
import math, random, time
import cairo
from look import WHITE, fill, line, oval, path, shade

LIGHT, MID, DEEP, EDGE = (.86, .99, 1), (.50, .87, 1), (.25, .62, .97), (.06, .24, .54)
PINK = (1, .62, .80)


def heart(c, x, y, r, alpha):
    path(c, (x, y + r), (x - r * 1.9, y - r * .3, x - r * .8, y - r * 1.5, x, y - r * .4), (x + r * .8, y - r * 1.5, x + r * 1.9, y - r * .3, x, y + r)); fill(c, PINK, alpha)


def body(c, top=-30, low=4):
    c.set_source(shade("line", (0, top, 0, low), (0, LIGHT), (.5, MID), (1, DEEP))); c.fill_preserve(); line(c, EDGE, 1.5)


def tail(c, swing, up=0):
    """swing: -1..1"""
    for color, width in ((EDGE, 9), (MID, 6.2)):
        c.move_to(-9, -5); c.curve_to(-24, -2, -29 - swing * 3, -14 - up, -23 - swing * 7, -27 - up); line(c, color, width)
    c.move_to(-25.5 - swing * 5, -21.5 - up); c.line_to(-23 - swing * 7, -27 - up); line(c, LIGHT, 5)


def head(c, x, y, mood, tilt=0):
    c.save(); c.translate(x, y); c.rotate(tilt); flat = 4 if mood == "scared" else 0
    for s in (-1, 1):
        path(c, (s * 17, -4), (s * (18 + flat), -14, s * (18 + flat * 2), -22 + flat * 2, s * (16 + flat * 2), -26 + flat * 2.4), (s * 11, -24, s * 7, -19, s * 4, -15)); body(c, -28, 2)
        path(c, (s * 14.5, -11), (s * (15.5 + flat), -16, s * (15.5 + flat * 1.6), -19 + flat * 2, s * (14.6 + flat * 1.6), -21.5 + flat * 2.2), (s * 12, -20, s * 9.5, -17, s * 8, -14.5)); fill(c, PINK, .75)
    path(c, (-20, -2), (-20, -19, 20, -19, 20, -2), (20, 13, 9, 14, 0, 14), (-9, 14, -20, 13, -20, -2)); body(c, -20, 22)
    for k in (-1, 0, 1): c.move_to(k * 4, -14.2 + abs(k)); c.line_to(k * 3, -9.6 + abs(k)); line(c, DEEP, 1.8, .7)        # stripes
    for s in (-1, 1):
        ex, ey = s * 9, 0
        if mood in ("purr", "sleep"):
            d = -1 if mood == "purr" else 1; path(c, (ex - 4, ey + 1 * -d), (ex - 2, ey + 4 * d, ex + 2, ey + 4 * d, ex + 4, ey + 1 * -d), close=False); line(c, EDGE, 2)
        elif mood == "blink": c.move_to(ex - 4, ey + 1); c.line_to(ex + 4, ey + 1); line(c, EDGE, 2)
        else:
            oval(c, ex, ey, 4.6, 5.6); fill(c, EDGE); oval(c, ex, ey + 2.6, 2.8, 1.9); fill(c, MID, .9)
            if mood == "scared": oval(c, ex, ey, 3.6, 4.6); fill(c, WHITE); oval(c, ex, ey, 1.4, 1.8); fill(c, EDGE)
            else: oval(c, ex - 1.4, ey - 2, 1.7, 2); fill(c, WHITE); oval(c, ex + 1.6, ey + 2, .8, .9); fill(c, WHITE)
        oval(c, s * 14, 5.4, 3, 1.7); fill(c, PINK, .6)
        for k in (0, 1): c.move_to(s * 16, 4 + k * 3); c.line_to(s * 23, 2.6 + k * 4.4); line(c, WHITE, .9, .85)
    path(c, (-1.6, 4), (1.6, 4), (0, 5.8)); fill(c, PINK)
    if mood in ("scared", "play"): oval(c, 0, 8.8, 2, 2.3); fill(c, EDGE)
    else: path(c, (-3.8, 6.8), (-2.8, 9, -.6, 8.8, 0, 6.6), (.6, 8.8, 2.8, 9, 3.8, 6.8), close=False); line(c, EDGE, 1.2)
    c.restore()


def butterfly(c, now):
    x, y = 8 + 13 * math.sin(now * 2.1), -72 + 5 * math.sin(now * 4.7); flap = .35 + .65 * abs(math.sin(now * 13))
    for s in (-1, 1): oval(c, x + s * 3 * flap, y - 1.4, 3 * flap, 3.2); fill(c, PINK, .95); oval(c, x + s * 2.4 * flap, y + 2.4, 2.2 * flap, 2); fill(c, LIGHT, .95)
    c.move_to(x, y - 3); c.line_to(x, y + 3.5); line(c, EDGE, 1.1)


def draw(c, mood="sit", now=None, moving=True):
    """Moods: sit blink purr sleep play scared. moving: False while nothing is animated."""
    now = time.time() if now is None else now; swing = math.sin(now * (9 if mood == "play" else 3)) if moving else .3
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.save(); c.translate(0, -2); c.scale(1, .22); c.set_source(shade("round", (0, 0, 2, 0, 0, 32), (0, MID, .75), (1, MID, 0))); c.arc(0, 0, 32, 0, 7); c.fill(); c.restore()
    c.push_group()
    if mood == "sleep":                                              # a loaf with its tail around
        path(c, (-25, -6), (-26, -26, 22, -27, 24, -7), (24, 1, 14, 0, 0, 0), (-14, 0, -24, 1, -25, -6)); body(c)
        head(c, 5, -16 + (math.sin(now * 1.6) * .8 if moving else 0), mood, .10)
        for color, width in ((EDGE, 8.5), (MID, 5.8)): c.move_to(-20, -5); c.curve_to(-12, -1, -4, -2, 3, -3); line(c, color, width)
    else:
        hop = -abs(math.sin(now * 7)) * 9 if mood == "play" and moving else 0; c.translate(0, hop)
        tail(c, swing, 9 if mood == "scared" else 0)
        path(c, (-13, -26), (-18, -10, -18, 0, -9, 0), (9, 0), (18, 0, 18, -10, 13, -26)); body(c)
        oval(c, 0, -12, 6.5, 8); fill(c, LIGHT, .6)
        for s in (-1, 1):
            if mood == "play" and s == 1: oval(c, 15, -27, 4.6, 5.4)          # one paw up, for the butterfly
            else: oval(c, s * 6, -2.8, 5.2, 3.6)
            body(c)
        head(c, 0, -34, mood, .09 * swing if mood == "purr" else .12 if mood == "play" else 0)
    c.set_operator(cairo.OPERATOR_ATOP)                              # hologram: scan lines, and a brighter band that travels down
    for y in range(-66, 2, 3): c.rectangle(-45, y, 90, 1); fill(c, WHITE, .24)
    if moving: c.rectangle(-45, -66 + now * 30 % 80, 90, 5); fill(c, WHITE, .4)
    picture = c.pop_group(); glitch = random.Random(int(now * 12)).random() < .05 and moving
    for top, bottom, shift in ((-95, -44, 0), (-44, -30, 3 if glitch else 0), (-30, 12, 0)):
        c.save(); c.rectangle(-60, top, 120, bottom - top); c.clip(); c.translate(shift, 0); c.set_source(picture); c.paint_with_alpha(.93); c.restore()
    if mood == "purr":
        for i in range(3): t = (now * .7 + i / 3) % 1; heart(c, -14 + i * 14 + 3 * math.sin(now * 3 + i), -56 - t * 24, 3.4, 1 - t)
    elif mood == "sleep":
        c.select_font_face("Ubuntu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        for i in range(2): c.set_font_size(9 + i * 4); c.move_to(20 + i * 7, -38 - i * 10); c.text_path("z"); c.set_source_rgba(*EDGE, 1); c.set_line_width(2.4); c.stroke_preserve(); fill(c, LIGHT)
    elif mood == "play": butterfly(c, now)
    elif mood == "scared":
        for s in (-1, 1): c.move_to(s * 22, -56); c.line_to(s * 27, -62); line(c, LIGHT, 2)
    c.restore()
