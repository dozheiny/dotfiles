#!/usr/bin/python3
"""Diana: a tiny android who lives in the corner of the screen and hacks things.

A fan-made companion inspired by Pragmata (Capcom). Art and lines are original.

    diana.py            start (does nothing if she is already here)
    diana.py toggle     call her, or send her away
    diana.py hack       play the hacking puzzle
    diana.py chess      play a chess puzzle
    diana.py say TEXT   make her say something
    diana.py key NAME   press a key in the puzzle (Left, Right, Up, Down, Return, Escape)
    diana.py quit

Left click: talk. Right click: hack. Middle click: chess. She only looks at the *names* of apps that
open, CPU load and battery; nothing is stored except your puzzle records.
"""
import ctypes, json, math, os, random, socket, subprocess, sys, threading, time
from pathlib import Path

sys.dont_write_bytecode = True          # keeps __pycache__ out of the dotfiles
import chessboard, look

RUN = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / "hypr" / os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "")
SOCK = RUN / "diana.sock"
STATE = Path.home() / ".local/state/diana.json"

# ── What she says ───────────────────────────────────────────────────────────

LINES = {
    "morning": ["Good morning! I already hacked the coffee machine. It said no.",
                "Morning! Systems online. Hair: untamed."],
    "day": ["Hi! I'm Diana. I live in this corner now.", "Boop. Connected!"],
    "evening": ["Good evening! What are we breaking into tonight? Legally."],
    "night": ["It's late... androids don't sleep. What's your excuse?"],
    "poke": ["Hey! That tickles my sensors.", "Yes? I was busy counting your pixels. 2,073,601. One is extra.",
             "I tried to hug the firewall. It was warm!", "Is a mouse a pet? Can I name yours?",
             "I can open any door. Except the pickle jar.", "Password strength: adorable.",
             "Did you know? I have zero bones. Probably.", "I read all your man pages. No pictures. Two stars.",
             "I asked the cat for root access. It asked for tuna.", "Hack the planet! ...Which one is this?",
             "sudo make me a sandwich. Please. I said please!", "Right click me. I dare you. It's hacking time.",
             "I found a bug! I named him Kevin.", "Beep boop. That was a joke. I can do jokes."],
    "mumble": ["la la la... port 22... port 80... port 443...", "I'm drawing a cat in your RAM. Don't look yet.",
               "Hmm. This cable goes to... the moon?", "Do clouds have a Wi-Fi password?",
               "I organized your electrons by color."],
    "stretch": ["You've been here an hour! Stretch. I'll guard the terminal.",
                "Water break! Humans are mostly water. I looked it up."],
    "busy": ["The CPU is sweating! Should I blow on it?", "Whoa, so many numbers at once!"],
    "low": ["Your battery is getting sleepy. Charger, please!"],
    "plugged": ["Mmm, electricity. Tastes like Tuesday."],
    "win": ["ACCESS GRANTED! I'm in!", "Too easy. Are you even locked?", "Hehe. Open sesame.sh!"],
    "perfect": ["PERFECT! Every single node! We're the best team!", "Flawless! I'm telling the cat about this."],
    "lose": ["Aww, it noticed us. Again?", "Error 404: victory not found. One more!"],
    "chess": ["Your move!", "I calculated 9 million moves. Then I got distracted by the horse.", "Look for checks and captures first!",
              "The little castle can't jump. I tried.", "Think, think, think..."],
    "good": ["Yes! Keep going!", "Ooh, sneaky. Next!", "They didn't see that coming!"],
    "wrong": ["Nope! Try another one.", "Hmm, my circuits say no.", "That one lets them escape!"],
    "chesswin": ["Checkmate-ish! We did it!", "Brilliant! The horse and I are proud.", "You out-computed a computer. Rude. Do it again!"],
    "hint": ["Psst... this piece.", "Psst... right there!"],
    "retreat": ["Tactical retreat!", "We'll be back. Dun dun duuun."],
    "bye": ["Okay! I'll be in the server room."],
}
APPS = [  # part of the window class, chance to comment, lines
    ("kitty", .15, ["Ooh, a terminal! Can I type? Just one rm? Kidding!", "Hacker window! My favorite."]),
    ("jetbrains", .7, ["The big IDE! Wake me up when it's done indexing.", "Time to write bugs. I mean code."]),
    ("code", .5, ["Coding time! I'll hold the semicolons."]),
    ("chrome", .15, ["Forty tabs? I can count higher. Try me."]),
    ("telegram", .4, ["Say hi from me!"]),
    ("steam", .9, ["Games?! Can I be player two?"]),
    ("vlc", .6, ["Movie! I'll make popcorn. What is popcorn?"]),
    ("wireshark", 1, ["You're reading packets? That's MY thing!"]),
    ("ghidra", 1, ["Reverse engineering! I feel seen."]),
    ("nautilus", .15, ["Files! I put them back exactly where I found them. Mostly."]),
]
TARGETS = ["the moon's Wi-Fi", "a suspicious toaster", "the office printer", "a vending machine", "Hugh's snack drawer",
           "a very serious robot", "the cat's treat box", "an elevator that plays jazz", "the sleep button of Monday"]

# ── The puzzle ──────────────────────────────────────────────────────────────

DIRS = {"Left": (-1, 0), "Right": (1, 0), "Up": (0, -1), "Down": (0, 1)}


class Board:
    """Move from the start to the goal without crossing your own trail."""

    def __init__(self, level=1, rng=random):
        self.n = min(5 + (level - 1) // 3, 7)
        self.level, self.target = level, rng.choice(TARGETS)
        self.limit = max(9, 21 - level)
        # Walk a random route first, then build the puzzle around it, so it can always be solved
        shortest = self.n + 2
        while True:
            route = [(rng.randrange(self.n), rng.randrange(self.n))]
            while len(route) < self.n * 2 + 2:
                steps = [c for c in self.around(route[-1]) if c not in route]
                if not steps:
                    break
                route.append(rng.choice(steps))
            far = abs(route[0][0] - route[-1][0]) + abs(route[0][1] - route[-1][1])
            if len(route) >= shortest and far >= 3:
                break
        self.route, self.goal, self.trail = route, route[-1], [route[0]]
        self.nodes = set(rng.sample(route[1:-1], min(2 + level // 3, 5, len(route) - 2)))
        free = [(x, y) for x in range(self.n) for y in range(self.n) if (x, y) not in route]
        self.walls = set(rng.sample(free, min(len(free), self.n + level // 2)))

    def around(self, cell):
        return [(cell[0] + dx, cell[1] + dy) for dx, dy in DIRS.values()
                if 0 <= cell[0] + dx < self.n and 0 <= cell[1] + dy < self.n]

    @property
    def got(self):
        return self.nodes & set(self.trail)

    def move(self, cell):
        """Returns None (not possible), 'step', 'win' or 'stuck'. Going back one cell undoes a step."""
        if len(self.trail) > 1 and cell == self.trail[-2]:
            self.trail.pop()
            return "step"
        if cell not in self.around(self.trail[-1]) or cell in self.trail or cell in self.walls:
            return None
        self.trail.append(cell)
        return "win" if cell == self.goal else "step"


# ── Drawing ─────────────────────────────────────────────────────────────────

W, H = 420, 560                       # window
PANEL = (20, 10, 380, 372)            # puzzle panel
SPRITE = (330, H - 8)                 # where her feet are
TEAL, BLUE, RED, YELLOW = (.37, .77, .71), (.5, .7, .88), (.9, .45, .48), (.91, .76, .48)


def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def oval(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def fill(c, color, alpha=1):
    c.set_source_rgba(*color, alpha); c.fill()


def text(c, s, x, y, size=11, color=(.86, .9, .91), width=None, bold=False, font="Ubuntu Sans, Vazirmatn", center=False):
    """Draws text and returns its (width, height)."""
    import gi
    gi.require_version("Pango", "1.0"); gi.require_version("PangoCairo", "1.0")
    from gi.repository import Pango, PangoCairo
    lay = PangoCairo.create_layout(c)
    lay.set_font_description(Pango.FontDescription(f"{font} {'Bold ' if bold else ''}{size}"))
    if width:
        lay.set_width(int(width * Pango.SCALE)); lay.set_wrap(Pango.WrapMode.WORD_CHAR)
    lay.set_text(s, -1)
    w, h = lay.get_pixel_size()
    if color:
        c.move_to(x - w / 2 if center else x, y); c.set_source_rgb(*color); PangoCairo.show_layout(c, lay)
    return w, h


def draw_bubble(c, message):
    w, h = text(c, message, 0, 0, 11.5, None, 250)
    bw, bh = w + 30, h + 22
    x, y = min(SPRITE[0] - bw / 2, W - bw - 8), SPRITE[1] - 178 - bh
    rounded(c, x, y, bw, bh, 14); c.set_source_rgba(.055, .08, .09, .93); c.fill_preserve()
    c.set_source_rgba(*TEAL, .8); c.set_line_width(1.5); c.stroke()
    c.move_to(SPRITE[0] - 8, y + bh - 1); c.line_to(SPRITE[0], y + bh + 10); c.line_to(SPRITE[0] + 8, y + bh - 1)
    c.close_path(); fill(c, (.055, .08, .09), .93)
    text(c, message, x + 15, y + 11, 11.5, width=w + 1)      # exact width, or right-to-left text escapes


def cell_rect(board, cell):
    size = 268 / board.n
    return PANEL[0] + 56 + cell[0] * size, PANEL[1] + 58 + cell[1] * size, size


def draw_panel(c, b, left, best, result=None):
    x, y, w, h = PANEL
    rounded(c, x, y, w, h, 16); c.set_source_rgba(.055, .08, .09, .95); c.fill_preserve()
    c.set_source_rgba(*{"win": TEAL, "lose": RED}.get(result, BLUE), .9); c.set_line_width(1.5); c.stroke()
    text(c, f"Hacking {b.target}", x + 18, y + 12, 12, bold=True)
    text(c, f"Level {b.level}   Best {best}   Nodes {len(b.got)}/{len(b.nodes)}", x + 18, y + 33, 9, (.6, .68, .7))
    for cx in range(b.n):
        for cy in range(b.n):
            cell = (cx, cy); px, py, s = cell_rect(b, cell); m = 3
            color, a = (.14, .2, .23), 1
            if cell in b.walls: color, a = RED, .38
            elif cell == b.goal: color = TEAL
            elif cell in b.trail: color, a = BLUE, .55
            elif cell in b.nodes: color, a = BLUE, .28
            rounded(c, px + m, py + m, s - 2 * m, s - 2 * m, 7); fill(c, color, a)
            mark = "✕" if cell in b.walls else "◎" if cell == b.goal else "◆" if cell in b.nodes else ""
            if mark:
                text(c, mark, px + s / 2, py + s / 2 - 12, 14, (.05, .08, .09) if cell == b.goal else (.9, .95, 1), center=True, font="DejaVu Sans")
    c.set_line_width(5); c.set_source_rgb(*BLUE)
    for i, cell in enumerate(b.trail):
        px, py, s = cell_rect(b, cell)
        (c.line_to if i else c.move_to)(px + s / 2, py + s / 2)
    c.stroke()
    px, py, s = cell_rect(b, b.trail[-1]); oval(c, px + s / 2, py + s / 2, 9, 9); fill(c, (1, 1, 1))
    share = max(0, left / b.limit)
    rounded(c, x + 18, y + h - 38, w - 36, 6, 3); fill(c, (.14, .2, .23))
    if share > .02:
        rounded(c, x + 18, y + h - 38, (w - 36) * share, 6, 3); fill(c, RED if share < .3 else TEAL)
    hint = {"win": "Access granted. Enter: next level   Esc: leave", "lose": "Locked out. Enter: try again   Esc: leave"}
    text(c, hint.get(result, "Arrows or click: move to ◎   ◆ bonus   ✕ firewall   Esc: leave"), x + w / 2, y + h - 25, 9, (.6, .68, .7), center=True)


PIECES = dict(zip("kqrbnp", "♚♛♜♝♞♟"))
SQ = 36                                # size of a chess square


def chess_square(z, x, y):
    """The square under a point in the window, seen from the side you play."""
    f, r = int((x - PANEL[0] - 46) // SQ), 7 - int((y - PANEL[1] - 54) // SQ)
    if 0 <= f < 8 and 0 <= r < 8: return (f, r) if z.white else (7 - f, 7 - r)


def draw_chess(c, z, level, comment, solved):
    x, y, w, h = PANEL
    rounded(c, x, y, w, h, 16); c.set_source_rgba(.055, .08, .09, .95); c.fill_preserve()
    c.set_source_rgba(*(TEAL if solved else BLUE), .9); c.set_line_width(1.5); c.stroke()
    text(c, f"Chess: find the best move for {'White' if z.white else 'Black'}", x + 18, y + 9, 12, bold=True)
    text(c, f"Puzzle {z.rating}   You {level}   Hints {z.hints}   Mistakes {z.mistakes}", x + 18, y + 30, 9, (.6, .68, .7))
    last = [chessboard.square(z.last[i:i + 2]) for i in (0, 2)] if z.last else []
    targets = {chessboard.square(m[2:4]) for m in z.pos.moves(z.picked)} if z.picked and z.my_turn else ()
    for f in range(8):
        for r in range(8):
            sq = (f, r); cx, cy = (f, 7 - r) if z.white else (7 - f, r)
            px, py = x + 46 + cx * SQ, y + 54 + cy * SQ
            c.rectangle(px, py, SQ, SQ); fill(c, (.60, .70, .72) if (f + r) % 2 else (.27, .40, .44))
            if sq in last: c.rectangle(px, py, SQ, SQ); fill(c, YELLOW, .45)
            if sq == z.picked: c.rectangle(px, py, SQ, SQ); fill(c, TEAL, .75)
            if sq in z.pos.at: draw_piece(c, z.pos.at[sq], px, py)
            if sq in targets:
                oval(c, px + SQ / 2, py + SQ / 2, 5, 5); fill(c, (.05, .35, .32), .85)
            if sq == z.cursor and not solved:
                rounded(c, px + 1.5, py + 1.5, SQ - 3, SQ - 3, 4); c.set_source_rgb(1, 1, 1); c.set_line_width(2); c.stroke()
    keys = "Enter: next puzzle   Tab: hacking   Esc: leave" if solved else "H: hint   Tab: hacking   Esc: leave"
    text(c, comment, x + w / 2, y + h - 30 + 4, 9.5, TEAL, center=True)
    c.save(); c.translate(x + 26, y + 54 + 8 * SQ); c.rotate(-math.pi / 2)      # along the board's left side
    text(c, keys, 4 * SQ, -9, 8.5, (.6, .68, .7), center=True); c.restore()


def draw_piece(c, piece, px, py):
    """The filled chess glyph with an outline, so both colors read on both squares."""
    import gi
    gi.require_version("Pango", "1.0"); gi.require_version("PangoCairo", "1.0")
    from gi.repository import Pango, PangoCairo
    lay = PangoCairo.create_layout(c); lay.set_font_description(Pango.FontDescription("DejaVu Sans 22"))
    lay.set_text(PIECES[piece.lower()], -1); w, h = lay.get_pixel_size()
    c.move_to(px + (SQ - w) / 2, py + (SQ - h) / 2); PangoCairo.layout_path(c, lay)
    white = piece.isupper()
    c.set_source_rgb(*((.06, .08, .1) if white else (.85, .9, .92))); c.set_line_width(2.4 if white else 1.6); c.stroke_preserve()
    fill(c, (1, 1, 1) if white else (.08, .1, .13))


# ── The program ─────────────────────────────────────────────────────────────

def send(command):
    try:
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(1); s.connect(str(SOCK)); s.sendall(command.encode()); return True
    except OSError:
        return False


def run(first_command):
    import gi
    gi.require_version("Gdk", "3.0"); gi.require_version("Gtk", "3.0")
    from gi.repository import Gdk, GLib, Gtk
    import cairo
    shell = ctypes.CDLL("libgtk-layer-shell.so.0")

    class Diana(Gtk.Window):
        def __init__(self):
            super().__init__(type=Gtk.WindowType.TOPLEVEL)
            self.message, self.message_until, self.mood, self.mood_until = "", 0, "calm", 0
            self.closed = False; self.bounce_from = 0; self.waving = False; self.animating = False
            self.board = self.result = None; self.deadline = 0; self.level = 1
            self.last_talk = 0; self.started = self.last_break = time.time()
            self.cpu = None; self.hot = 0; self.on_ac = self.power()[1]; self.warned = False
            try: saved = json.loads(STATE.read_text())
            except (OSError, ValueError): saved = {}
            self.best = saved.get("best", 0); self.chess = saved.get("chess", 700); self.seen = saved.get("seen", [])
            self.puzzles = [l.split("|") for l in Path(__file__).resolve().with_name("puzzles.txt").read_text().splitlines() if l[0] != "#"]
            self.comment = ""

            self.set_visual(self.get_screen().get_rgba_visual()); self.set_app_paintable(True)
            self.set_size_request(W, H)
            self.ptr = ctypes.c_void_p(hash(self))
            shell.gtk_layer_init_for_window(self.ptr)
            shell.gtk_layer_set_namespace(self.ptr, b"diana")
            shell.gtk_layer_set_layer(self.ptr, 2)                       # top: fullscreen windows cover her
            for edge in (1, 3): shell.gtk_layer_set_anchor(self.ptr, edge, 1)   # right, bottom
            self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
            self.connect("draw", self.on_draw); self.connect("button-press-event", self.on_click)
            self.connect("key-press-event", self.on_key); self.connect("destroy", Gtk.main_quit)
            self.connect("realize", lambda *_: self.set_input())
            self.show_all()

            GLib.timeout_add(3500, self.blink); GLib.timeout_add_seconds(5, self.watch)
            hour = time.localtime().tm_hour
            when = "night" if hour < 5 else "morning" if hour < 11 else "day" if hour < 18 else "evening" if hour < 23 else "night"
            self.wave(); self.say(random.choice(LINES[when]), "happy")

        # -- looks
        def on_draw(self, _w, c):
            c.set_operator(cairo.OPERATOR_SOURCE); c.set_source_rgba(0, 0, 0, 0); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
            now = time.time()
            if self.playing_chess():
                draw_chess(c, self.board, self.chess, self.comment, self.result)
            elif self.board:
                draw_panel(c, self.board, self.deadline - now, self.best, self.result)
            elif now < self.message_until:
                draw_bubble(c, self.message)
            t = now - self.bounce_from
            bob = -abs(math.sin(t * 9)) * 9 * (1 - t / 1.4) if t < 1.4 else 0
            c.save(); c.translate(*SPRITE)
            wave = .75 + .25 * math.sin(t * 14) if self.waving and t < 1.4 else 0
            look.draw(c, self.current_mood(), self.closed, bob, wave); c.restore()

        def current_mood(self):
            if self.board and not self.result and time.time() >= self.mood_until: return "think" if self.playing_chess() else "hack"
            if time.time() < self.mood_until: return self.mood
            hour = time.localtime().tm_hour
            return "sleepy" if hour < 6 and time.time() - self.last_talk > 60 else "calm"

        def set_input(self):
            """Only she (and the puzzle) take clicks; the rest of the window lets them through."""
            region = cairo.Region(cairo.RectangleInt(SPRITE[0] - 50, SPRITE[1] - 165, 100, 165))
            if self.board: region.union(cairo.RectangleInt(*PANEL))
            self.input_shape_combine_region(region)

        def animate(self, seconds):
            """Redraw at 30 fps for a moment. Otherwise she only redraws to blink."""
            self.animate_until = time.time() + seconds
            if not self.animating:
                self.animating = True; GLib.timeout_add(33, self.frame)

        def frame(self):
            self.queue_draw(); self.animating = time.time() < self.animate_until
            return self.animating

        def bounce(self): self.bounce_from = time.time(); self.waving = False; self.animate(1.5)
        def wave(self): self.bounce(); self.waving = True

        def blink(self):
            def opened(): self.closed = False; self.queue_draw(); return False
            self.closed = True; self.queue_draw(); GLib.timeout_add(140, opened)
            GLib.timeout_add(random.randint(2500, 7000), self.blink)
            return False

        # -- talking
        def say(self, message, mood="calm"):
            seconds = 3 + len(message) * .055; now = time.time()
            self.message, self.message_until, self.mood, self.mood_until, self.last_talk = message, now + seconds, mood, now + seconds, now
            self.queue_draw(); GLib.timeout_add(int(seconds * 1000) + 50, lambda: self.queue_draw() or False)

        def remark(self, lines, mood="calm", pause=120):
            """Something she says on her own: not during a puzzle, do not disturb, or too often."""
            if self.board or time.time() - self.last_talk < pause: return False
            try:
                if subprocess.run(["dunstctl", "is-paused"], capture_output=True, text=True, timeout=1).stdout.strip() == "true": return False
            except (OSError, subprocess.TimeoutExpired): pass
            self.say(random.choice(lines), mood); self.bounce(); return True

        # -- noticing things
        def power(self):
            for bat in Path("/sys/class/power_supply").glob("BAT*"):
                try: return int((bat / "capacity").read_text()), (bat / "status").read_text().strip() != "Discharging"
                except (OSError, ValueError): pass
            return 100, True

        def watch(self):
            fields = [int(v) for v in Path("/proc/stat").read_text().split("\n", 1)[0].split()[1:9]]
            total, idle = sum(fields), fields[3] + fields[4]
            if self.cpu and total > self.cpu[0]:
                load = 1 - (idle - self.cpu[1]) / (total - self.cpu[0]); self.hot = self.hot + 1 if load > .8 else 0
                if self.hot == 3: self.remark(LINES["busy"], "panic", 600)
            self.cpu = total, idle
            level, ac = self.power()
            if ac and not self.on_ac: self.warned = False; self.remark(LINES["plugged"], "happy", 20)
            if not ac and level <= 25 and not self.warned: self.warned = self.remark(LINES["low"], "panic", 10)
            self.on_ac = ac
            now = time.time()
            if now - self.last_break > 3600:
                if self.remark(LINES["stretch"], "happy"): self.last_break = now
            elif random.random() < 5 / 1500: self.remark(LINES["mumble"], pause=600)   # about every 25 minutes
            return True

        def opened(self, app):
            for part, chance, lines in APPS:
                if part in app.lower():
                    if random.random() < chance: self.remark(lines, "happy", 180)
                    return

        # -- hacking
        def open_panel(self, board):
            self.board = board; self.result = None; self.mood_until = 0
            shell.gtk_layer_set_layer(self.ptr, 3); shell.gtk_layer_set_keyboard_mode(self.ptr, 1)   # keyboard is ours
            self.set_input(); self.queue_draw()

        def save(self):
            try:
                STATE.parent.mkdir(parents=True, exist_ok=True)
                STATE.write_text(json.dumps({"best": self.best, "chess": self.chess, "seen": self.seen}))
            except OSError: pass

        def hack(self):
            self.open_panel(Board(self.level)); self.deadline = time.time() + self.board.limit
            GLib.timeout_add(100, self.tick, self.board)

        def tick(self, board):
            if self.board is not board or self.result: return False
            if time.time() > self.deadline: self.finish("lose")
            self.queue_draw(); return True

        def step(self, cell):
            if self.board and not self.result:
                if self.board.move(cell) == "win": self.finish("win")
                self.queue_draw()

        def finish(self, result):
            self.result = result; b = self.board
            if result == "win":
                kind = "perfect" if b.got == b.nodes else "win"; self.level = b.level + 1
                if b.level > self.best:
                    self.best = b.level; self.save()
            else:
                kind = "lose"; self.level = max(1, b.level - 1)
            self.outcome = kind; self.mood = "panic" if kind == "lose" else "happy"; self.mood_until = time.time() + 600; self.bounce()

        # -- chess
        def playing_chess(self): return isinstance(self.board, chessboard.ChessPuzzle)

        def play_chess(self):
            fresh = [p for p in self.puzzles if p[0] not in self.seen]
            if not fresh: self.seen = []; fresh = self.puzzles          # solved them all: start over
            fresh.sort(key=lambda p: abs(int(p[3]) - self.chess))
            self.open_panel(chessboard.ChessPuzzle(*random.choice(fresh[:12]))); self.comment = random.choice(LINES["chess"])
            GLib.timeout_add(900, self.opponent, self.board)

        def opponent(self, board):
            if self.board is board: board.reply(); self.queue_draw()
            return False

        def chess_answer(self, answer):
            z = self.board
            if answer == "wrong":
                self.comment = random.choice(LINES["wrong"]); self.mood, self.mood_until = "panic", time.time() + 1.2
                GLib.timeout_add(1250, lambda: self.queue_draw() or False)
            elif answer == "good":
                self.comment = random.choice(LINES["good"]); GLib.timeout_add(700, self.opponent, z)
            elif answer == "win":
                self.result, self.outcome, self.comment = "win", "chesswin", random.choice(LINES["chesswin"])
                clean = not z.hints and not z.mistakes
                self.chess = max(400, min(2200, self.chess + (40 if clean else -20))); self.seen.append(z.ident); self.save()
                self.mood, self.mood_until = "happy", time.time() + 600; self.bounce()
            self.queue_draw()

        def chess_key(self, key):
            z = self.board
            if key in DIRS:
                dx, dy = DIRS[key]; side = 1 if z.white else -1; f, r = z.cursor
                z.cursor = max(0, min(7, f + dx * side)), max(0, min(7, r - dy * side)); self.queue_draw()
            elif key in ("Return", "KP_Enter", "space"): self.chess_answer(z.pick(z.cursor))
            elif key in ("h", "H", "Arabic_alef") and z.my_turn: z.hint(); self.comment = LINES["hint"][min(z.hints, 2) - 1]; self.queue_draw()

        def leave(self):
            outcome = self.result and self.outcome
            self.board = self.result = None; self.mood_until = 0
            shell.gtk_layer_set_layer(self.ptr, 2); shell.gtk_layer_set_keyboard_mode(self.ptr, 0); self.set_input()
            self.say(random.choice(LINES[outcome or "retreat"]), "calm" if outcome in (None, "lose") else "happy")

        # -- input
        def on_key(self, _w, event):
            if self.board: self.press(Gdk.keyval_name(event.keyval))
            return bool(self.board)

        def press(self, key):
            if not self.board: return
            chess = self.playing_chess()
            if key == "Escape": self.leave()
            elif key in ("Tab", "ISO_Left_Tab"): self.hack() if chess else self.play_chess()
            elif self.result: (self.play_chess if chess else self.hack)() if key in ("Return", "KP_Enter", "space") else None
            elif chess: self.chess_key(key)
            elif key in DIRS:
                x, y = self.board.trail[-1]; self.step((x + DIRS[key][0], y + DIRS[key][1]))

        def on_click(self, _w, event):
            if event.type != Gdk.EventType.BUTTON_PRESS: return True
            if self.board:
                if self.result: (self.play_chess if self.playing_chess() else self.hack)(); return True
                if self.playing_chess():
                    sq = chess_square(self.board, event.x, event.y)
                    if sq: self.chess_answer(self.board.pick(sq))
                    return True
                for x in range(self.board.n):
                    for y in range(self.board.n):
                        px, py, s = cell_rect(self.board, (x, y))
                        if px <= event.x < px + s and py <= event.y < py + s: self.step((x, y))
            elif event.button == 3: self.hack()
            elif event.button == 2: self.play_chess()
            else: self.bounce(); self.say(random.choice(LINES["poke"]), random.choice(("happy", "calm")))
            return True

        def command(self, text):
            word, _, rest = text.partition(" ")
            if word in ("toggle", "quit"):
                if self.board: self.leave()
                self.wave(); self.say(random.choice(LINES["bye"]), "happy"); GLib.timeout_add(1800, Gtk.main_quit)
            elif word == "hack":
                self.leave() if self.board else self.hack()
            elif word == "chess":
                self.leave() if self.board else self.play_chess()
            elif word == "say" and rest: self.bounce(); self.say(rest[:300], "happy")
            elif word == "key": self.press(rest)
            elif word == "opened": self.opened(rest)
            return False

    # Only one of her
    lock = open(RUN / "diana.lock", "w")
    import fcntl
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: return
    SOCK.unlink(missing_ok=True)
    server = socket.socket(socket.AF_UNIX); server.bind(str(SOCK)); server.listen()
    diana = Diana()

    def listen():
        while True:
            conn, _ = server.accept()
            with conn:
                conn.settimeout(1)
                try: GLib.idle_add(diana.command, conn.recv(2000).decode(errors="replace").strip())
                except OSError: pass

    def hyprland():
        with socket.socket(socket.AF_UNIX) as s:
            s.connect(str(RUN / ".socket2.sock"))
            for line in s.makefile(errors="replace"):
                if line.startswith("openwindow>>"):
                    parts = line[12:].split(",", 3)
                    if len(parts) > 2: GLib.idle_add(diana.command, "opened " + parts[2])
        GLib.idle_add(Gtk.main_quit)       # Hyprland is gone

    for job in (listen, hyprland): threading.Thread(target=job, daemon=True).start()
    if first_command == "hack": diana.hack()
    if first_command == "chess": diana.play_chess()
    Gtk.main()
    SOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    args = " ".join(sys.argv[1:])
    if args in ("-h", "--help"): print(__doc__)
    elif args and send(args): pass
    elif args in ("", "toggle", "hack", "chess"): run(args)
    else: sys.exit("Diana isn't here. Start her with: diana.py")
