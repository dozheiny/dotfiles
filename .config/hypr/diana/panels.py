"""Diana's two games: the hacking grid and the chess puzzles. Rules, drawing and input.

A panel draws itself at 0,0 and gets keys and mouse positions from the window (diana.py),
which it calls back as `host`: line(kind), react(mood, seconds), animate(seconds),
later(ms, function), open(kind), close(), finished(kind, ...).
"""
import math, random, time

import chessboard
from lines import TARGETS
from look import fill, oval

W, H = 440, 520
INK, TEXT, DIM, TILE = (.078, .094, .106), (.89, .92, .93), (.56, .61, .64), (.135, .16, .18)
ICE, GOOD, SNOW, RED, YELLOW = (.61, .765, .835), (.56, .76, .62), (.80, .89, .93), (.90, .45, .48), (.89, .75, .47)
DIRS = {"Left": (-1, 0), "Right": (1, 0), "Up": (0, -1), "Down": (0, 1)}
ENTER = ("Return", "KP_Enter", "space")


def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def layout(c, font):
    import gi
    gi.require_version("Pango", "1.0"); gi.require_version("PangoCairo", "1.0")
    from gi.repository import Pango, PangoCairo
    lay = PangoCairo.create_layout(c); lay.set_font_description(Pango.FontDescription(font))
    return lay, Pango, PangoCairo


def text(c, s, x, y, size=11, color=TEXT, width=None, bold=False, font="Ubuntu Sans, Vazirmatn", align=0):
    """Draws text and returns its size. align: 0 left of x, .5 centered on x, 1 right of x."""
    lay, Pango, PangoCairo = layout(c, f"{font} {'Bold ' if bold else ''}{size}")
    if width: lay.set_width(int(width * Pango.SCALE)); lay.set_wrap(Pango.WrapMode.WORD_CHAR)
    lay.set_text(s, -1); w, h = lay.get_pixel_size()
    if color: c.move_to(x - w * align, y); c.set_source_rgb(*color); PangoCairo.show_layout(c, lay)
    return w, h


def inside(rect, x, y): return rect[0] <= x < rect[0] + rect[2] and rect[1] <= y < rect[1] + rect[3]


def button(c, rect, label, key="", hover=False, main=False):
    x, y, w, h = rect
    rounded(c, x, y, w, h, h / 2); fill(c, ICE if main else (.20, .235, .26) if hover else TILE)
    if hover and main: rounded(c, x, y, w, h, h / 2); fill(c, (1, 1, 1), .2)
    lw, lh = text(c, label, 0, 0, 10, None, bold=main); kw = text(c, key, 0, 0, 8, None)[0] if key else -6
    left = x + (w - lw - kw - 6) / 2
    text(c, label, left, y + (h - lh) / 2, 10, INK if main else TEXT, bold=main)
    if key: text(c, key, left + lw + 6, y + (h - lh) / 2 + 2.5, 8, (.10, .24, .30) if main else DIM)


# ── The hacking grid ────────────────────────────────────────────────────────

class Board:
    """Move from the start to the goal without crossing your own trail."""

    def __init__(self, level=1, rng=random):
        self.n = min(5 + (level - 1) // 3, 7)
        self.level, self.target = level, rng.choice(TARGETS)
        self.limit = max(9, 21 - level)
        # Walk a random route first, then build the puzzle around it, so it can always be solved
        while True:
            route = [(rng.randrange(self.n), rng.randrange(self.n))]
            while len(route) < self.n * 2 + 2:
                steps = [c for c in self.around(route[-1]) if c not in route]
                if not steps: break
                route.append(rng.choice(steps))
            far = abs(route[0][0] - route[-1][0]) + abs(route[0][1] - route[-1][1])
            if len(route) >= self.n + 2 and far >= 3: break
        self.route, self.goal, self.trail = route, route[-1], [route[0]]
        self.nodes = set(rng.sample(route[1:-1], min(2 + level // 3, 5, len(route) - 2)))
        free = [(x, y) for x in range(self.n) for y in range(self.n) if (x, y) not in route]
        self.walls = set(rng.sample(free, min(len(free), self.n + level // 2)))

    def around(self, cell):
        return [(cell[0] + dx, cell[1] + dy) for dx, dy in DIRS.values()
                if 0 <= cell[0] + dx < self.n and 0 <= cell[1] + dy < self.n]

    def options(self): return [c for c in self.around(self.trail[-1]) if c not in self.trail and c not in self.walls]

    @property
    def got(self): return self.nodes & set(self.trail)

    def move(self, cell):
        """Returns None (not possible), 'step' or 'win'. Going back one cell undoes a step."""
        if len(self.trail) > 1 and cell == self.trail[-2]: self.trail.pop(); return "step"
        if cell not in self.options(): return None
        self.trail.append(cell)
        return "win" if cell == self.goal else "step"


class Panel:
    """What both games share: frame, tabs, buttons."""
    kind = ""

    def __init__(self, host):
        self.host, self.mouse, self.result, self.hot = host, (-1, -1), None, []

    def frame(self, c, color):
        rounded(c, 0, 0, W, H, 18); c.set_source_rgba(*INK, .96); c.fill_preserve()
        c.set_source_rgba(*color, .9); c.set_line_width(1.5); c.stroke()
        self.hot = []
        rounded(c, 16, 12, 184, 28, 14); fill(c, TILE)
        for i, (kind, label) in enumerate((("hack", "Hacking"), ("chess", "Chess"))):
            rect = (16 + i * 92, 12, 92, 28); on = kind == self.kind
            if on: rounded(c, *rect, 14); fill(c, ICE)
            text(c, label, rect[0] + 46, 17.5, 10, INK if on else TEXT if inside(rect, *self.mouse) else DIM, bold=on, align=.5)
            if not on: self.hot.append((rect, lambda k=kind: self.host.open(k)))
        rect = (W - 44, 12, 28, 28)
        oval(c, W - 30, 26, 14, 14); fill(c, RED if inside(rect, *self.mouse) else TILE)
        text(c, "✕", W - 30, 18, 10, align=.5, font="DejaVu Sans"); self.hot.append((rect, self.host.close))

    def buttons(self, c, specs):
        """specs: (label, key, action, is the main one)"""
        gap = 10; w = (W - 40 - gap * (len(specs) - 1)) / len(specs)
        for i, (label, key, action, main) in enumerate(specs):
            rect = (20 + i * (w + gap), H - 46, w, 32)
            button(c, rect, label, key, inside(rect, *self.mouse), main); self.hot.append((rect, action))

    def over_button(self): return any(inside(r, *self.mouse) for r, _ in self.hot)

    def mouse_down(self, x, y, right=False):
        self.mouse = x, y
        if right: return self.cancel()
        for rect, action in self.hot:
            if inside(rect, x, y): return action()
        self.grab(x, y)

    def mouse_move(self, x, y, held): self.mouse = x, y
    def mouse_up(self, x, y): pass
    def grab(self, x, y): pass
    def cancel(self): pass


class HackPanel(Panel):
    kind, X, Y, SIZE = "hack", 53, 112, 334

    def __init__(self, host, level, best):
        super().__init__(host); self.board, self.best = Board(level), best
        self.started = None; self.left = self.board.limit; self.bump = (None, 0); self.dragging = False

    # -- playing
    def tick(self):
        """Called 10 times a second. The clock waits for your first move."""
        if self.started and not self.result:
            self.left = max(0, self.board.limit - (time.time() - self.started))
            if not self.left: self.end("lose")

    def step(self, cell):
        if self.result: return
        answer = self.board.move(cell)
        if answer is None: self.bump = (cell, time.time()); self.host.animate(.4); return
        if not self.started: self.started = time.time()
        if answer == "win": self.tick(); self.end("win") if not self.result else None

    def end(self, result):
        self.result, self.dragging = result, False; perfect = self.board.got == self.board.nodes
        self.host.finished("perfect" if result == "win" and perfect else result, level=self.board.level)

    def undo(self):
        if not self.result and len(self.board.trail) > 1: self.board.trail.pop()

    def restart(self):
        if not self.result: del self.board.trail[1:]

    def again(self): self.host.open("hack")

    def press(self, key):
        if key in DIRS: x, y = self.board.trail[-1]; self.step((x + DIRS[key][0], y + DIRS[key][1]))
        elif key in ("BackSpace", "u"): self.undo()
        elif key == "r": self.restart()
        elif key == "n" or (self.result and key in ENTER): self.again()

    def cell(self, x, y):
        s = self.SIZE / self.board.n; c = int((x - self.X) // s), int((y - self.Y) // s)
        return c if 0 <= c[0] < self.board.n and 0 <= c[1] < self.board.n else None

    def grab(self, x, y):
        cell = self.cell(x, y)
        if cell and not self.result: self.dragging = True; cell != self.board.trail[-1] and self.step(cell)

    def mouse_move(self, x, y, held):
        super().mouse_move(x, y, held); cell = self.cell(x, y)
        if held and self.dragging and cell and cell in self.board.around(self.board.trail[-1]) and cell not in self.board.walls: self.step(cell)

    def mouse_up(self, x, y): self.dragging = False
    def cancel(self): self.undo()

    # -- drawing
    def draw(self, c):
        b, now = self.board, time.time(); s = self.SIZE / b.n
        self.frame(c, {"win": GOOD, "lose": RED}.get(self.result, ICE))
        text(c, f"Hacking {b.target}", 20, 50, 13, bold=True)
        text(c, f"Level {b.level}  ·  best {self.best}  ·  bonus {len(b.got)}/{len(b.nodes)}", 20, 73, 9.5, DIM)
        share = self.left / b.limit; hurry = RED if share < .3 else GOOD
        text(c, f"{self.left:.0f} s" if self.started else "starts when you move", W - 20, 73, 9.5, hurry if self.started else DIM, align=1)
        rounded(c, 20, 96, W - 40, 6, 3); fill(c, TILE)
        if share > .02: rounded(c, 20, 96, (W - 40) * share, 6, 3); fill(c, hurry)
        at = lambda cell: (self.X + cell[0] * s, self.Y + cell[1] * s)
        options = () if self.result else b.options(); hover = self.cell(*self.mouse)
        for cell in ((x, y) for x in range(b.n) for y in range(b.n)):
            px, py = at(cell); m = 3; box = (px + m, py + m, s - 2 * m, s - 2 * m, 9); mark, tint = "", TEXT
            color, a = TILE, 1
            if cell in b.walls: color, a, mark, tint = RED, .22, "✕", RED
            elif cell == b.goal: color, mark, tint = GOOD, "◎", INK
            elif cell in b.trail: color, a = SNOW, .40
            if cell in b.nodes: mark, tint = "◆", YELLOW if cell not in b.trail else TEXT
            rounded(c, *box); fill(c, color, a)
            if cell in options:                                   # where you can go next
                rounded(c, *box); c.set_source_rgba(1, 1, 1, .9 if cell == hover else .35); c.set_line_width(1.6); c.stroke()
            if cell == self.bump[0] and now - self.bump[1] < .35:
                rounded(c, *box); fill(c, RED, .8 * (1 - (now - self.bump[1]) / .35))
            if mark: text(c, mark, px + s / 2, py + s / 2 - 13, 15, tint, align=.5, font="DejaVu Sans")
        def trail(cells, color, alpha, width):
            for i, cell in enumerate(cells): px, py = at(cell); (c.line_to if i else c.move_to)(px + s / 2, py + s / 2)
            c.set_line_join(1); c.set_line_cap(1); c.set_source_rgba(*color, alpha); c.set_line_width(width); c.stroke()
        if self.result == "lose": trail(b.route, YELLOW, .8, 4)       # how it could have gone
        trail(b.trail, SNOW, 1, 6)
        px, py = at(b.trail[-1]); oval(c, px + s / 2, py + s / 2, 10, 10); fill(c, (1, 1, 1))
        oval(c, px + s / 2, py + s / 2, 5, 5); fill(c, SNOW)
        if self.result:
            win = self.result == "win"
            note = ("perfect run" if b.got == b.nodes else f"{len(b.got)} of {len(b.nodes)} bonus") + f", {self.left:.0f} s left" if win else "the yellow line was one way in"
            head = "ACCESS GRANTED" if win else "LOCKED OUT"; tone = GOOD if win else RED
            wide = text(c, head, 0, 0, 12, None, bold=True)[0] + 10 + text(c, note, 0, 0, 10, None)[0]; x = (W - wide) / 2
            x += text(c, head, x, 448, 12, tone, bold=True)[0] + 10; text(c, note, x, 450.5, 10)
            self.buttons(c, [("Next level" if win else "Try again", "Enter", self.again, True)])
        else:
            x = 74
            for mark, tint, label in (("◎", GOOD, "goal"), ("◆", YELLOW, "bonus"), ("✕", RED, "firewall")):
                x += text(c, mark, x, 450, 10, tint, font="DejaVu Sans")[0] + 5; x += text(c, label, x, 450.5, 9, DIM)[0] + 16
            text(c, "arrows or drag", W - 74, 450.5, 9, DIM, align=1)
            self.buttons(c, [("Undo", "⌫", self.undo, False), ("Start over", "R", self.restart, False), ("New", "N", self.again, False)])


# ── Chess ───────────────────────────────────────────────────────────────────

PIECES = dict(zip("kqrbnp", "♚♛♜♝♞♟"))
THEMES = {"mateIn1": "mate in 1", "mateIn2": "mate in 2", "mateIn3": "mate in 3", "mateIn4": "mate in 4", "hangingPiece": "hanging piece",
          "discoveredAttack": "discovered attack", "backRankMate": "back rank mate"}


class ChessPanel(Panel):
    kind, X, Y, S = "chess", 44, 92, 44

    def __init__(self, host, puzzle, rating):
        super().__init__(host); self.z, self.rating, self.gain = chessboard.ChessPuzzle(*puzzle), rating, 0
        self.comment, self.tone = host.line("chess"), DIM
        self.slide = self.bad = None; self.drag = None; self.keys = self.showing = False; self.hinted, self.stage = None, 0
        host.later(800, self.opponent)

    def tick(self): pass

    # -- playing
    def opponent(self):
        if self.z.done < len(self.z.line) and not self.z.my_turn:
            self.z.reply(); self.moved()
            if self.showing: self.host.later(700, self.show_step)

    def moved(self): self.slide = (self.z.last, time.time()); self.host.animate(.3)

    def play(self, start, end, dropped=False):
        answer = self.z.play(start, end)
        if answer is None: return
        if answer == "wrong":
            self.bad = (end, time.time()); self.comment, self.tone = self.host.line("wrong"), RED
            self.host.react("panic", 1.2); self.host.animate(.7); return
        self.after(answer, dropped)

    def after(self, answer, dropped=False):
        if not dropped: self.moved()
        if answer == "good":
            if not self.showing: self.comment, self.tone = self.host.line("good"), GOOD
            self.host.later(550, self.opponent)
        else:
            self.result = "win"; clean = not self.z.hints and not self.z.mistakes
            self.gain = self.host.finished("shown" if self.showing else "chesswin", puzzle=self.z.ident, clean=clean)
            self.comment = "That's how it goes. Next one's yours!" if self.showing else self.host.line("chesswin"); self.tone = GOOD

    def hint(self):
        if self.result or not self.z.my_turn or self.showing: return
        before = self.z.done; self.keys = True                       # piece, then square, then the solution
        if self.hinted != before: self.hinted, self.stage = before, 0
        if self.stage == 2: return self.show()
        self.stage += 1; move = self.z.line[before]; self.z.hints += 1
        self.z.picked = chessboard.square(move[:2]); self.z.cursor = chessboard.square(move[2:4]) if self.stage > 1 else self.z.picked
        self.comment, self.tone = self.host.hint(min(self.stage, 2)), YELLOW

    def show(self):
        if self.result or self.showing: return
        self.showing = True; self.z.hints += 1; self.comment, self.tone = "Watch closely!", YELLOW
        if self.z.my_turn: self.show_step()

    def show_step(self):
        if self.z.my_turn: m = self.z.line[self.z.done]; self.after(self.z.play(chessboard.square(m[:2]), chessboard.square(m[2:4])))

    def new(self): self.host.open("chess")

    def press(self, key):
        z = self.z
        if key == "n" or (self.result and key in ENTER): self.new()
        elif self.result or self.showing: return
        elif key == "h": self.hint()
        elif key == "s": self.show()
        elif key in DIRS:
            (dx, dy), side = DIRS[key], 1 if z.white else -1; f, r = z.cursor; self.keys = True
            z.cursor = max(0, min(7, f + dx * side)), max(0, min(7, r - dy * side))
        elif key in ENTER and z.my_turn:
            self.keys = True
            if z.pos.mine(z.cursor): z.picked = None if z.picked == z.cursor else z.cursor
            elif z.picked: self.play(z.picked, z.cursor)

    def square_at(self, x, y):
        """The square under a point, seen from the side you play."""
        f, r = int((x - self.X) // self.S), 7 - int((y - self.Y) // self.S)
        if 0 <= f < 8 and 0 <= r < 8: return (f, r) if self.z.white else (7 - f, 7 - r)

    def grab(self, x, y):
        sq, z = self.square_at(x, y), self.z; self.keys = False
        if not sq or not z.my_turn or self.showing: return
        if z.pos.mine(sq): self.drag = (sq, sq == z.picked, x, y); z.picked = z.cursor = sq
        elif z.picked: self.play(z.picked, sq)

    def mouse_up(self, x, y):
        if not self.drag: return
        (start, again, *_), sq = self.drag, self.square_at(x, y); self.drag = None
        if sq == start: self.z.picked = None if again else start
        elif sq and not self.z.pos.mine(sq): self.play(start, sq, dropped=True)

    def cancel(self): self.z.picked = self.drag = None

    # -- drawing
    def corner(self, sq):
        f, r = sq; return (self.X + (f if self.z.white else 7 - f) * self.S, self.Y + (7 - r if self.z.white else r) * self.S)

    def piece(self, c, piece, x, y, size=27, alpha=1):
        lay, _, PangoCairo = layout(c, f"DejaVu Sans {size}"); lay.set_text(PIECES[piece.lower()], -1); w, h = lay.get_pixel_size()
        c.move_to(x + (self.S - w) / 2, y + (self.S - h) / 2); PangoCairo.layout_path(c, lay); white = piece.isupper()
        c.set_source_rgba(*((.06, .08, .1) if white else (.85, .9, .92)), alpha); c.set_line_width(2.6 if white else 1.6); c.stroke_preserve()
        fill(c, (1, 1, 1) if white else (.08, .1, .13), alpha)

    def draw(self, c):
        z, S, now = self.z, self.S, time.time(); side = "White" if z.white else "Black"
        self.frame(c, GOOD if self.result else ICE)
        themes = [THEMES.get(t, t) for t in z.themes]
        title = "Solved!" if self.result and not self.showing else "Solution" if self.showing else f"Find the best move for {side}"
        text(c, title, 20, 46, 13, bold=True)
        gain = f"  ({self.gain:+d})" if self.result and self.gain else ""
        text(c, f"Your rating {self.rating + self.gain}{gain}  ·  puzzle {z.rating}" + (f"  ·  {', '.join(themes[:2])}" if self.result and themes else ""), 20, 68, 9.5, DIM)
        for i in range(len(z.line) // 2):                              # one dot per move you have to find
            x = W - 26 - (len(z.line) // 2 - 1 - i) * 16; done = z.done // 2 > i
            oval(c, x, 57, 5, 5); fill(c, GOOD if done else TILE)
        last = [chessboard.square(z.last[i:i + 2]) for i in (0, 2)] if z.last else []
        targets = {chessboard.square(m[2:4]) for m in z.pos.moves(z.picked)} if z.picked and z.my_turn else ()
        check = next(s for s, p in z.pos.at.items() if p == ("K" if z.pos.white else "k")) if z.pos.check() else None
        over = self.square_at(*self.mouse); moving = None
        if self.slide and now - self.slide[1] < .2: moving = chessboard.square(self.slide[0][2:4])
        for sq in ((f, r) for f in range(8) for r in range(8)):
            x, y = self.corner(sq); light = sum(sq) % 2; box = (x, y, S, S)
            c.rectangle(*box); fill(c, (.78, .84, .87) if light else (.34, .45, .52))
            if sq in last: c.rectangle(*box); fill(c, YELLOW, .42)
            if sq == z.picked: c.rectangle(*box); fill(c, ICE, .75)
            if sq == check: oval(c, x + S / 2, y + S / 2, S / 2 - 1, S / 2 - 1); fill(c, RED, .85)
            if self.bad and self.bad[0] == sq and now - self.bad[1] < .6: c.rectangle(*box); fill(c, RED, 1 - (now - self.bad[1]) / .6)
            ink = (.34, .45, .52) if light else (.78, .84, .87)          # a-h and 1-8 along the edge
            if y > self.Y + 6.5 * S: text(c, "abcdefgh"[sq[0]], x + S - 3, y + S - 14, 7.5, ink, bold=True, align=1)
            if x < self.X + S / 2: text(c, str(sq[1] + 1), x + 3, y + 1, 7.5, ink, bold=True)
            if sq in targets and sq in z.pos.at: oval(c, x + S / 2, y + S / 2, S / 2 - 3, S / 2 - 3); c.set_source_rgba(*GOOD, .95); c.set_line_width(3.5); c.stroke()
            if sq in z.pos.at and sq != moving: self.piece(c, z.pos.at[sq], x, y, alpha=.3 if self.drag and self.drag[0] == sq else 1)
            if sq in targets and sq not in z.pos.at: oval(c, x + S / 2, y + S / 2, 6.5, 6.5); fill(c, (.16, .30, .13), .85)
            if (sq in targets and sq == over) or (self.keys and sq == z.cursor and not self.result):
                c.rectangle(x + 1.5, y + 1.5, S - 3, S - 3); c.set_source_rgb(1, 1, 1); c.set_line_width(2.5); c.stroke()
        if moving and moving in z.pos.at:
            t = 1 - (1 - (now - self.slide[1]) / .2) ** 3; a, b = self.corner(chessboard.square(self.slide[0][:2])), self.corner(moving)
            self.piece(c, z.pos.at[moving], a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if self.drag: self.piece(c, z.pos.at[self.drag[0]], self.mouse[0] - S / 2, self.mouse[1] - S / 2 - 3, 32)
        text(c, self.comment, W / 2, self.Y + 8 * S + 7, 10.5, self.tone, align=.5)
        if self.result: self.buttons(c, [("Next puzzle", "Enter", self.new, True)])
        else: self.buttons(c, [("Hint", "H", self.hint, False), ("Solution", "S", self.show, False), ("Skip", "N", self.new, False)])
