"""Draws Diana with cairo. Original chibi fan art; feet at 0,0 and about 165 px tall."""
import math, random, time
import cairo

HEIGHT = 168
IRIS = ((.83, .92, .86), (.45, .60, .57), (.17, .26, .30))          # soft grey-green: bottom, middle, top
GLOW = ((.80, 1, 1), (.10, .70, 1), (.02, .28, .62))                # the same while hacking
CYAN, NAVY, WHITE = (.35, .85, 1), (.10, .13, .27), (1, 1, 1)
HAIR = [(1, .975, .88), (.965, .895, .73), (.875, .765, .585), (.72, .58, .43)]  # ash blonde: light to shade
SKIN, SKIN_D, BLUSH = (1, .935, .895), (.965, .80, .75), (1, .52, .50)
BLUE = [(.42, .62, 1), (.17, .36, .93), (.08, .17, .62)]            # quilted jacket
INK, HAIR_INK, BLUE_INK = (.29, .18, .22), (.56, .42, .33), (.05, .10, .38)     # thin colored outlines, never black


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


def paint(c, source, ink=INK, width=.9):
    """Fill the path and give it a soft outline."""
    c.set_source(source) if isinstance(source, cairo.Pattern) else c.set_source_rgb(*source)
    c.fill_preserve(); line(c, ink, width)


def spark(c, rng, x1, y1, x2, y2):
    """A little lightning bolt."""
    pts = [(x1 + (x2 - x1) * i / 6 + rng.uniform(-5, 5) * (0 < i < 6), y1 + (y2 - y1) * i / 6 + rng.uniform(-5, 5) * (0 < i < 6)) for i in range(7)]
    for width, color, alpha in ((4, CYAN, .3), (1.3, (.85, .97, 1), .95)):
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; line(c, color, width, alpha)


def glow(c, power):
    # She charges through the floor, so it glows where she stands
    c.save(); c.translate(0, -2); c.scale(1, .2)
    c.set_source(shade("round", (0, 0, 2, 0, 0, 38), (0, CYAN, .6 * power), (1, CYAN, 0))); c.arc(0, 0, 38, 0, 7); c.fill(); c.restore()


def legs(c):
    for s in (-1, 1):
        path(c, (s * 1.8, -36), (s * 2, -27, s * 3, -22, s * 3.2, -17), (s * 3, -11, s * 4, -8, s * 3.4, -5), (s * 2.6, -1, s * 5, 0, s * 8, 0), (s * 13.6, 0, s * 13.4, -3.8, s * 9.8, -6.6),
             (s * 9.6, -10, s * 11.2, -14, s * 11, -19), (s * 11, -25, s * 12.6, -29, s * 12.8, -36))
        paint(c, shade("line", (s * 1, 0, s * 13, 0), (0, SKIN_D), (.4, SKIN), (1, SKIN)))
        path(c, (s * 1.2, -38), (s * 1.6, -25.6), (s * 5, -24, s * 9, -24, s * 12.4, -25.6), (s * 13.6, -38)); paint(c, NAVY, (.04, .06, .17))   # shorts
        for t in (0, 1): c.move_to(s * (7.6 + t * 2.4), -.7); c.line_to(s * (7.7 + t * 2.3), -2.4); line(c, SKIN_D, .7)


def back_hair(c, lift, sway):
    """A long wavy mass behind her, lighter towards the ends."""
    tone = shade("line", (0, -130, 0, -16), (0, HAIR[3]), (.45, HAIR[2]), (1, HAIR[1])); L = lift; w = sway
    for s in (-1, 1):
        o = s * L
        path(c, (0, -140), (s * 30, -140, s * 40, -128, s * 40, -108), (s * 41 + o * .4, -92, s * 36 + o * .6, -82, s * 39 + o * .8 + w * .5, -66),
             (s * 42 + o + w, -52, s * 50 + o + w, -44, s * 45 + o + w, -29), (s * 43 + o + w, -35, s * 41 + o + w, -37, s * 38 + o + w, -39),
             (s * 40 + o + w, -30, s * 36 + o + w, -22, s * 30 + o * .8 + w, -18), (s * 32 + o * .8 + w, -25, s * 30 + o * .7 + w, -30, s * 27 + o * .6 + w, -33),
             (s * 27 + o * .5 + w, -25, s * 22 + o * .4 + w, -18, s * 15 + w, -15), (s * 17 + w, -23, s * 12, -40, 0, -48))
        paint(c, tone, HAIR_INK)
        for x0, x1, x2, y in ((34, 35, 41, -36), (29, 31, 33, -26), (23, 25, 25, -24)):       # strands
            c.move_to(s * x0, -100); c.curve_to(s * x1 + o * .5, -84, s * (x1 - 4) + o * .6 + w * .5, -62, s * x2 + o * .8 + w, y); line(c, HAIR[3], .8, .45)
            c.move_to(s * (x0 + 2), -92); c.curve_to(s * (x1 + 2) + o * .5, -80, s * (x1 - 1) + o * .6 + w * .5, -62, s * (x2 + 1.5) + o * .8 + w, y - 6); line(c, HAIR[0], .9, .5)


def jacket(c):
    """An oversized puffer jacket: gentle quilting, light from the upper left."""
    shape = lambda: path(c, (-11, -86), (-17, -84, -18, -78, -18, -74), (-21, -71, -21, -65, -19.6, -62), (-23, -59, -23, -53, -21.4, -50), (-25, -47, -25, -40, -21, -37.6),
                         (-8, -34.6, 8, -34.6, 21, -37.6), (25, -40, 25, -47, 21.4, -50), (23, -53, 23, -59, 19.6, -62), (21, -65, 21, -71, 18, -74), (18, -78, 17, -84, 11, -86))
    shape(); c.set_source(shade("line", (-22, -84, 20, -40), (0, BLUE[0]), (.45, BLUE[1]), (1, BLUE[2]))); c.fill()
    c.save(); shape(); c.clip()
    for y, w in ((-74, 19), (-62, 21), (-50, 23), (-37, 23)):          # under each roll a shadow, on it a soft light
        path(c, (-w - 3, y - 5), (-w * .4, y - .6, w * .4, y - .6, w + 3, y - 5), (w + 3, y), (w * .4, y + 3.4, -w * .4, y + 3.4, -w - 3, y)); fill(c, BLUE[2], .55)
        c.move_to(-w + 2, y - 8.6); c.curve_to(-w * .6, y - 6.8, -w * .35, y - 6.2, -3, y - 6); line(c, (.72, .84, 1), 2.4, .55)
        c.move_to(w - 3, y - 8.6); c.curve_to(w * .7, y - 7, w * .4, y - 6.4, 5, y - 6); line(c, (.55, .72, 1), 1.6, .35)
        if y > -40: continue
        c.move_to(-w - 2, y); c.curve_to(-w * .4, y + 3.4, w * .4, y + 3.4, w + 2, y); line(c, BLUE_INK, .9, .85)
    c.restore(); shape(); line(c, BLUE_INK, 1)
    c.move_to(0, -80); c.line_to(0, -35.4); line(c, NAVY, 2.4); c.move_to(0, -79); c.line_to(0, -36); c.set_dash([.8, 1.5]); line(c, (.85, .9, 1), .9); c.set_dash([])
    c.rectangle(5.4, -60, 9, 5.2); fill(c, (.96, .97, 1)); c.rectangle(6.2, -59.1, 2.3, 3.4); fill(c, (1, .5, .2)); c.rectangle(9.4, -58.8, 4, .9); c.rectangle(9.4, -56.9, 2.8, .9); fill(c, NAVY)   # name patch


def arm(c, s, x, y, start=None, hand=True):
    """A loose sleeve from the shoulder to x, y, narrow at the top and puffy at the wrist; fingertips peek out."""
    x0, y0 = start or (s * 14.5, -80); dx, dy = x - x0, y - y0; n = math.hypot(dx, dy) or 1; ux, uy = dx / n, dy / n; nx, ny = -uy, ux
    at = lambda t, off: (x0 + dx * t + nx * off, y0 + dy * t + ny * off)
    for k in (-1.7, 0, 1.7) if hand else ():                         # fingers
        a, b = at(1, k), (x + ux * (5.6 - abs(k) * .5) + nx * k * 1.1, y + uy * (5.6 - abs(k) * .5) + ny * k * 1.1)
        for color, width in ((INK, 4.1), (SKIN, 2.7)): c.move_to(*a); c.line_to(*b); line(c, color, width)
    if hand: c.move_to(*at(1, -1.7)); c.line_to(*at(1, 1.7)); c.line_to(x + ux * 3.6, y + uy * 3.6); line(c, SKIN, 2.4)
    shape = lambda: path(c, at(-.08, -5.2), (*at(.12, -8), *at(.3, -7), *at(.46, -6.2)), (*at(.6, -9), *at(.84, -9), *at(.92, -5.6)), at(1.02, -4.8),
                         (*at(1.06, -2), *at(1.06, 2), *at(1.02, 4.8)), at(.92, 5.6), (*at(.84, 9), *at(.6, 9), *at(.46, 6.2)), (*at(.3, 7), *at(.12, 8), *at(-.08, 5.2)))
    shape(); c.set_source(shade("line", (x0 - 7, y0 - 4, x0 + 9, y0 + 5) if abs(uy) > abs(ux) else (0, min(y, y0) - 7, 0, max(y, y0) + 7), (0, BLUE[0]), (.5, BLUE[1]), (1, BLUE[2]))); c.fill()
    c.save(); shape(); c.clip()
    path(c, at(.93, -9), at(.93, 9), at(1.2, 9), at(1.2, -9)); fill(c, NAVY if hand else BLUE[2])                              # cuff
    for t in (.46, .92): c.move_to(*at(t, -9)); c.curve_to(*at(t + .05, -3), *at(t + .05, 3), *at(t, 9)); line(c, BLUE_INK, .9, .85)
    side = 1 if (nx + ny) < 0 else -1
    for a, b in ((.06, .36), (.56, .82)): c.move_to(*at(a, 3.6 * side)); c.curve_to(*at(a + .08, 4.6 * side), *at(b - .08, 4.8 * side), *at(b, 3.6 * side)); line(c, (.72, .84, 1), 2, .6)
    c.restore(); shape(); line(c, BLUE_INK, 1)


def collar(c):
    path(c, (-13, -78), (-17.5, -84, -17, -90, -13, -93), (13, -93), (17, -90, 17.5, -84, 13, -78), (6, -74.6, -6, -74.6, -13, -78))
    paint(c, shade("line", (-14, -90, 14, -76), (0, (.27, .34, .58)), (.6, NAVY), (1, (.06, .08, .18))), (.04, .06, .17), 1)
    c.move_to(0, -84); c.line_to(0, -76); line(c, (.85, .9, 1), .9, .8)


# The head has its own coordinates: chin at 0,0

def eye(c, s, mood, closed):
    x, y = s * 14.6, -23
    if mood == "happy" or closed or mood == "sleepy":
        d = 1 if mood == "happy" else -1; y0 = y + (3.4 if d == 1 else 1.5)
        path(c, (x - 8, y0), (x - 5, y0 - 8.4 * d, x + 5, y0 - 8.4 * d, x + 8, y0), (x + 5, y0 - 5.6 * d, x - 5, y0 - 5.6 * d, x - 8, y0)); paint(c, INK, INK, .9)
        if d == -1:
            for k in (.45, .85): c.move_to(x + s * 8 * k, y0 + 5 - 4 * k * k); c.line_to(x + s * (8 * k + 2.2), y0 + 7 - 4 * k * k); line(c, INK, .9)
        return
    small = mood == "panic"
    shape = lambda: path(c, (x - s * 8, y - 1.5), (x - s * 7, y - 10.5, x + s * 5, y - 12.5, x + s * 8.6, y - 3), (x + s * 9, y + 4, x + s * 5, y + 9.6, x - s * .5, y + 9.6), (x - s * 5, y + 9.4, x - s * 8, y + 4, x - s * 8, y - 1.5))
    shape(); fill(c, (1, .99, .985)); c.save(); shape(); c.clip()
    low, mid, top = GLOW if mood == "hack" else IRIS
    ix, iy, ir, jr = x - s * .3, y - .2, (4 if small else 7.3), (4.8 if small else 9.3)
    oval(c, ix, iy, ir, jr); c.set_source(shade("line", (0, iy - jr, 0, iy + jr), (0, top), (.55, mid), (1, low))); c.fill()
    if not small:
        for k in range(9):                                           # fine rays in the iris
            a = math.pi * (.08 + .105 * k); c.move_to(ix + math.cos(a) * 3.2, iy + math.sin(a) * 4.4); c.line_to(ix + math.cos(a) * 6, iy + math.sin(a) * 7.8); line(c, low, .7, .6)
    oval(c, ix, iy, ir - .3, jr - .3); line(c, top, .9, .85)
    oval(c, ix, iy - .6, ir * .43, jr * .45); fill(c, (.06, .09, .13), .95)
    if mood == "hack": c.new_sub_path(); c.arc(ix, iy, 5.2, time.time() * 4, time.time() * 4 + 4.2); line(c, WHITE, .9, .9)
    path(c, (x - 11, y - 14), (x + 11, y - 14), (x + 11, y - 5), (x + 4, y - 7.4, x - 4, y - 7.4, x - 11, y - 5)); fill(c, (.30, .20, .32), .28)   # shadow of the lid
    c.restore()
    oval(c, ix - 2.7, iy - 4, 2.3, 2.9); fill(c, WHITE); oval(c, ix + 2.9, iy + 3.6, 1.2, 1.5); fill(c, WHITE, .95); oval(c, ix - 3.4, iy + 2.6, .7, .8); fill(c, WHITE, .8)
    path(c, (x - s * 8.6, y - .6), (x - s * 7.4, y - 11, x + s * 5.4, y - 13.4, x + s * 9, y - 3.6), (x + s * 9.8, y - 3.6, x + s * 10.8, y - 4.4, x + s * 11.4, y - 5.4),
         (x + s * 11, y - 1.8, x + s * 9.6, y - .2, x + s * 8.6, y + .8), (x + s * 6.6, y - 9.4, x - s * 5, y - 9.8, x - s * 8.6, y - .6)); paint(c, INK, INK, .5)   # lashes, thick in the middle
    c.move_to(x - s * 5, y - 11.4); c.curve_to(x - s * 1, y - 13.6, x + s * 4, y - 13.4, x + s * 7.4, y - 10.2); line(c, (.80, .56, .50), .8, .9)     # fold of the lid
    c.move_to(x + s * 1, y + 9.8); c.curve_to(x + s * 3.6, y + 9.6, x + s * 5.6, y + 8.4, x + s * 6.8, y + 6.4); line(c, INK, .8, .6)


def face(c, mood, closed):
    shape = lambda: path(c, (-30.5, -40), (-33, -20, -26, -7.5, -10, -2), (-4, -.2, 4, -.2, 10, -2), (26, -7.5, 33, -20, 30.5, -40), (30, -76, -30, -76, -30.5, -40))
    shape(); paint(c, shade("round", (-4, -26, 8, 0, -32, 40), (0, (1, .965, .935)), (.65, SKIN), (1, SKIN_D)), (.80, .56, .50), .9)
    c.save(); shape(); c.clip(); c.rectangle(-34, -76, 68, 44); c.set_source(shade("line", (0, -50, 0, -34), (0, SKIN_D, .5), (1, SKIN_D, 0))); c.fill(); c.restore()   # shadow of the fringe
    for s in (-1, 1):
        c.save(); c.translate(s * 20.5, -11.8); c.scale(1, .55); c.set_source(shade("round", (0, 0, 0, 0, 0, 7.5), (0, BLUSH, .50), (.5, BLUSH, .28), (1, BLUSH, 0))); c.arc(0, 0, 7.5, 0, 7); c.fill(); c.restore()
        for k in (0, 1): c.move_to(s * (19 + k * 2.6), -11); c.line_to(s * (20 + k * 2.6), -12.8); line(c, (.95, .45, .45), .7, .6)
        eye(c, s, mood, closed)
        up, tilt = {"panic": (-3.4, -2), "happy": (-2, -.5), "hack": (.6, 2.6), "think": (-1.6 if s == 1 else .4, 0)}.get(mood, (0, -.6))
        path(c, (s * 7.6, -39 + up + tilt), (s * 12, -41.6 + up, s * 17, -41.4 + up, s * 21.4, -37.8 + up - tilt * .5), (s * 17, -40 + up, s * 12, -40 + up, s * 7.6, -39 + up + tilt)); paint(c, HAIR[3], HAIR[3], .8)
    c.move_to(-.6, -12.4); c.curve_to(-.1, -11.8, .5, -11.8, 1, -12.3); line(c, (.86, .56, .52), 1)
    mouth = (.66, .22, .28)
    if mood in ("happy", "hack"):
        shape = lambda: path(c, (-5, -8.8), (-2, -7.8, 2, -7.8, 5, -8.8), (4.4, -2, -4.4, -2, -5, -8.8))
        shape(); fill(c, mouth); c.save(); shape(); c.clip(); oval(c, 0, -2.6, 3.4, 2.2); fill(c, (1, .56, .56)); c.rectangle(-5, -9, 10, 1.7); fill(c, WHITE); c.restore(); shape(); line(c, INK, .8)
    elif mood == "panic": oval(c, 0, -5.9, 2.2, 2.8); fill(c, mouth); oval(c, 0, -5.9, 2.2, 2.8); line(c, INK, .8)
    elif mood == "sleepy": oval(c, 0, -6.4, 1.4, 1.2); fill(c, mouth)
    elif mood == "think": c.move_to(-1.8, -6.6); c.curve_to(-.2, -5.8, 1.8, -6.2, 3.2, -7.4); line(c, INK, 1.1)
    else: c.move_to(-4.2, -8.2); c.curve_to(-2, -5.4, 2, -5.4, 4.2, -8.2); line(c, INK, 1.2); c.move_to(-1.2, -4.4); c.line_to(1.2, -4.4); line(c, SKIN_D, 1)


def front_hair(c, lift, sway):
    tone = shade("line", (0, -86, 0, 14), (0, HAIR[1]), (.16, HAIR[0]), (.36, HAIR[1]), (1, HAIR[2]))
    under = shade("line", (0, -80, 0, -20), (0, HAIR[1]), (1, HAIR[2]))
    # the crown, down to the hairline
    path(c, (-36, -34), (-42, -66, -27, -86, 3, -86), (30, -86, 42, -66, 36, -34), (34, -42, 30, -48, 24, -52), (18, -57, 12, -58, 8, -59), (-6, -58, -26, -52, -36, -34)); paint(c, tone, HAIR_INK)
    for s in (-1, 1):                                                # long wavy locks beside the face, over the jacket
        o = s * lift
        path(c, (s * 29, -58), (s * 40, -46, s * 38, -26, s * 34 + o * .5, -12), (s * 31 + o * .7, 0, s * 37 + o + sway, 10, s * 31 + o + sway, 27),
             (s * 31 + o + sway, 20, s * 28 + o + sway, 16, s * 26.5 + o * .8 + sway * .8, 11), (s * 24 + o * .5, 2, s * 28, -8, s * 30, -18), (s * 32, -30, s * 32, -44, s * 26, -56)); paint(c, tone, HAIR_INK)
        c.move_to(s * 33.5, -42); c.curve_to(s * 36, -26, s * 31 + o * .5, -12, s * 30.5 + o * .7, 0); c.curve_to(s * 31 + o * .8, 8, s * 33 + o + sway, 12, s * 31.5 + o + sway, 20); line(c, HAIR[3], .8, .55)
        c.move_to(s * 35.4, -36); c.curve_to(s * 36.4, -22, s * 33 + o * .5, -12, s * 32.4 + o * .7, -2); line(c, HAIR[0], 1.3, .8)
    # the fringe: broad locks that fall from the parting to both sides
    locks = (((3, -84), (-26, -83, -39, -58, -33.5, -21), (-30, -36, -24, -48, -6, -60)), ((9, -84), (31, -83, 41, -58, 34.5, -21), (31, -38, 26, -48, 14, -60)),
             ((4, -83), (-20, -80, -31, -56, -25, -30), (-19, -40, -12, -50, 1, -60)), ((8, -83), (26, -80, 34, -56, 27.5, -30), (22, -40, 17, -50, 9, -58)),
             ((9, -82), (18, -76, 22, -56, 17, -35), (12, -43, 9, -50, 8, -58)), ((5, -83), (-12, -78, -21, -54, -13.5, -31.5), (-8, -40, 0, -48, 8, -59)),
             ((7, -82), (-2, -72, -7, -52, -1.5, -36), (2, -43, 6, -50, 9.5, -59)))
    for i, (start, down, back) in enumerate(locks):
        path(c, start, down, back); c.set_source(tone if i not in (3, 6) else shade("line", (0, -84, 0, -30), (0, HAIR[1]), (.35, HAIR[0]), (1, HAIR[1]))); c.fill()
        c.move_to(*start); c.curve_to(*down); c.curve_to(*back); line(c, HAIR_INK, .9, .9)
        tx, ty = down[4:]; mx = (down[2] + back[2]) / 2                # one strand along the middle
        c.move_to(start[0], start[1] + 5); c.curve_to((down[0] + start[0]) / 2, down[1] + 7, mx, -56, tx, ty - 9); line(c, HAIR[3], .7, .45)
    # shine: a broken band around the crown
    for x1, y1, cx, cy, x2, y2, w in ((-31, -56, -29, -63, -24, -67.5, 2.6), (-20, -69, -16, -72.5, -11, -74, 3), (-7, -74.8, -5, -75.4, -3, -75.6, 2.4), (14, -75, 20, -73.4, 24, -69.6, 3), (28, -65, 31, -61, 32, -56, 2.4)):
        c.move_to(x1, y1); c.curve_to(cx, cy, cx, cy, x2, y2); line(c, WHITE, w, .7)
    for x1, y1, *b in ((5, -85.4, 6, -92, 12, -95.5, 18, -92.5), (-37, -40, -42, -34, -42, -27, -45 - lift, -22), (37, -42, 42, -36, 42, -28, 44.5 + lift, -24)):   # flyaway hairs
        c.move_to(x1, y1); c.curve_to(*b); line(c, HAIR_INK, 1.9); c.move_to(x1, y1); c.curve_to(*b); line(c, HAIR[1], 1.1)


def draw(c, mood="calm", eyes_closed=False, bob=0.0, wave=0.0):
    """Moods: calm happy hack panic sleepy think"""
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    now = time.time(); hack = mood == "hack"; lift = 5 + 2 * math.sin(now * 3) if hack else 0; sway = -bob * .35
    glow(c, 1 if hack else .5); c.translate(0, bob)
    c.translate(0, 9); back_hair(c, lift, sway); c.translate(0, -9); legs(c); c.translate(0, 9); jacket(c)
    if not hack and mood != "panic":
        arm(c, -1, -23.5, -50)
        if mood != "think" and not wave: arm(c, 1, 23.5, -50)
    collar(c)
    c.save(); c.translate(0, -84)
    if mood in ("think", "sleepy", "happy"): c.rotate({"think": .07, "sleepy": -.06, "happy": -.035}[mood])      # tilts her head
    face(c, mood, eyes_closed); front_hair(c, lift, sway); c.restore()
    if mood == "think": arm(c, 1, 23.5, -59, hand=False); arm(c, 1, 11, -82, (22.5, -61))      # hand to her chin
    elif wave and not hack and mood != "panic": arm(c, 1, 31, -69, hand=False); arm(c, 1, 31 + 16 * wave, -97, (30.5, -72))      # .5 to 1: the forearm swings
    if mood == "panic":
        arm(c, -1, -34, -94); arm(c, 1, 34, -94)
        path(c, (33, -146), (29.4, -138, 30.4, -134, 33.6, -134), (37, -134, 37.4, -139, 33, -146)); paint(c, (.70, .90, 1), (.30, .55, .8), .9)     # a drop of sweat
    if hack:
        rng = random.Random(int(now * 10)); arm(c, -1, -24, -58); arm(c, 1, 24, -58)
        c.rectangle(-16, -70, 32, 24.6); fill(c, (.03, .14, .34), .85)                       # her hacking grid
        for x in range(4):
            for y in range(3): c.rectangle(-14.2 + x * 7.3, -68.3 + y * 7.4, 6.2, 6.2); fill(c, CYAN, rng.choice((.25, .4, .95)))
        c.rectangle(-16, -70, 32, 24.6); line(c, (.8, .97, 1), 1, .95)
        side = rng.choice((-1, 1)); spark(c, rng, -28, -55, -17, -59); spark(c, rng, 28, -55, 17, -59)
        if rng.random() < .5: spark(c, rng, side * 46, -110, side * 51, -50)
    c.restore()
