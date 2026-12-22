#!/usr/bin/python3
"""Diana: a tiny android who lives in the corner of the screen and hacks things.

A fan-made companion inspired by Pragmata (Capcom). Art and lines are original.

    diana.py            start (does nothing if she is already here)
    diana.py toggle     call her, or send her away
    diana.py hack       play the hacking puzzle
    diana.py chess      play a chess puzzle
    diana.py say TEXT   make her say something
    diana.py dance      she dances
    diana.py key NAME   press a key in the puzzle (Left, Right, Up, Down, Return, Escape)
    diana.py quit

Left click: talk and pick a game. Click her kitty to pet it. Right click: they leave. She notices window titles (which
app, command or file, and whether Claude is working), CPU load, battery and the lock screen.
Nothing leaves this computer, and only your puzzle records are stored. Her lines are in lines.py.
"""
import ctypes, json, math, os, random, socket, subprocess, sys, threading, time
from pathlib import Path

sys.dont_write_bytecode = True          # keeps __pycache__ out of the dotfiles
import kitty, look
from look import fill
from panels import INK, TEAL, ChessPanel, HackPanel, button, inside, rounded, text
import panels
from lines import APPS, LINES
from senses import Senses

RUN = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / "hypr" / os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "")
SOCK = RUN / "diana.sock"
KEYS = {43: "h", 57: "n", 27: "r", 39: "s", 30: "u"}      # by position, so they work in FA too
STATE = Path.home() / ".local/state/diana.json"

# ── Where things are ────────────────────────────────────────────────────────

W, H = 460, 546 + look.HEIGHT           # window
PANEL = (10, 6)                       # puzzle panel
SPRITE = (382, H - 8)                 # where her feet are
KITTY = (SPRITE[0] - 88, H - 8)        # and her kitty's paws


def draw_bubble(c, message, choices, mouse):
    """Returns the rectangles of the bubble and of its buttons."""
    w, h = text(c, message, 0, 0, 11.5, None, 250); w = max(w, 184 if choices else 0)
    bw, bh = w + 30, h + 22 + (40 if choices else 0)
    x, y = min(SPRITE[0] - bw / 2, W - bw - 8), SPRITE[1] - look.HEIGHT - 14 - bh
    c.new_path(); c.move_to(SPRITE[0] - 8, y + bh - 1); c.line_to(SPRITE[0], y + bh + 9); c.line_to(SPRITE[0] + 8, y + bh - 1); fill(c, TEAL)
    rounded(c, x, y, bw, bh, 14); c.set_source_rgba(*INK, .95); c.fill_preserve()
    c.set_source_rgba(*TEAL, .8); c.set_line_width(1.5); c.stroke()
    text(c, message, x + 15, y + 11, 11.5, width=w + 1)      # exact width, or right-to-left text escapes
    rects = {}
    for i, (kind, label) in enumerate((("hack", "Hack"), ("chess", "Chess")) if choices else ()):
        r = rects[kind] = (x + 15 + i * (w + 8) / 2, y + bh - 42, (w - 8) / 2, 30); button(c, r, label, hover=inside(r, *mouse), main=i == 0)
    return (x, y, bw, bh), rects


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
            self.closed = False; self.bounce_from = 0; self.waving = False; self.bubble = (0, 0, 0, 0); self.animate_until = 0; self.animating = False
            self.panel = None; self.level = 1; self.choices = False; self.hot = {}; self.mouse = (-1, -1); self.leaving = 0; self.hand = False; self.outcome = None
            self.last_talk = 0; self.started = self.last_break = time.time()
            self.cpu = None; self.sweat = 0; self.senses = Senses(); self.locked = 0; self.missed = False; self.bags = {}; self.pokes = []; self.cat_mood = "sit"; self.cat_until = 0; self.dance_until = 0; self.dizzy_until = 0; self.on_ac = self.power()[1]; self.warned = False
            try: saved = json.loads(STATE.read_text())
            except (OSError, ValueError): saved = {}
            self.best = saved.get("best", 0); self.chess = saved.get("chess", 700); self.seen = saved.get("seen", [])
            self.puzzles = [l.split("|") for l in Path(__file__).resolve().with_name("puzzles.txt").read_text().splitlines() if l[0] != "#"]

            self.set_visual(self.get_screen().get_rgba_visual()); self.set_app_paintable(True)
            self.set_size_request(W, H)
            self.ptr = ctypes.c_void_p(hash(self))
            shell.gtk_layer_init_for_window(self.ptr)
            shell.gtk_layer_set_namespace(self.ptr, b"diana")
            shell.gtk_layer_set_layer(self.ptr, 2)                       # top: fullscreen windows cover her
            for edge in (1, 3): shell.gtk_layer_set_anchor(self.ptr, edge, 1)   # right, bottom
            M = Gdk.EventMask; self.add_events(M.BUTTON_PRESS_MASK | M.BUTTON_RELEASE_MASK | M.POINTER_MOTION_MASK | M.LEAVE_NOTIFY_MASK)
            self.connect("draw", self.on_draw); self.connect("button-press-event", self.on_click)
            self.connect("motion-notify-event", self.on_motion); self.connect("button-release-event", self.on_release); self.connect("leave-notify-event", self.on_leave)
            self.connect("key-press-event", self.on_key); self.connect("destroy", Gtk.main_quit)
            self.connect("realize", lambda *_: self.set_input())
            self.show_all()

            GLib.timeout_add(3500, self.blink); GLib.timeout_add_seconds(5, self.watch)
            hour = time.localtime().tm_hour
            when = "night" if hour < 5 else "morning" if hour < 11 else "day" if hour < 18 else "evening" if hour < 23 else "night"
            self.wave(); self.say(self.line(when), "happy")

        # -- looks
        def on_draw(self, _w, c):
            c.set_operator(cairo.OPERATOR_SOURCE); c.set_source_rgba(0, 0, 0, 0); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
            now = time.time(); fade = 1 - min(1, max(0, now - self.leaving - 1.3) / .4) if self.leaving else 1
            if fade < 1: c.push_group()
            if self.panel:
                c.save(); c.translate(*PANEL); self.panel.draw(c); c.restore()
            elif now < self.message_until:
                bubble, self.hot = draw_bubble(c, self.message, self.choices, self.mouse)
                if self.choices and bubble != self.bubble: self.bubble = bubble; self.set_input()
            t = now - self.bounce_from
            bob = -abs(math.sin(t * 9)) * 9 * (1 - t / 1.4) if t < 1.4 else 0
            c.save(); c.translate(*SPRITE)
            if now < self.dizzy_until: c.rotate(.13 * math.sin(t * 7) * min(1, self.dizzy_until - now))
            elif now < self.dance_until: c.rotate(.09 * math.sin(now * 8)); bob = -abs(math.sin(now * 8)) * 7
            wave = .75 + .25 * math.sin(t * 14) if self.waving and t < 1.4 else 0
            look.draw(c, self.current_mood(), self.closed, bob, wave); c.restore()
            c.save(); c.translate(*KITTY); kitty.draw(c, self.kitty_mood(), now, self.animating); c.restore()
            if fade < 1: c.pop_group_to_source(); c.paint_with_alpha(fade)

        def current_mood(self):
            if self.panel and time.time() >= self.mood_until: return "think" if self.panel.kind == "chess" else "hack"
            if time.time() < self.mood_until: return self.mood
            if self.senses.claude_works: return "think"                  # she thinks along with Claude
            hour = time.localtime().tm_hour
            return "sleepy" if hour < 6 and time.time() - self.last_talk > 60 else "calm"

        def kitty_mood(self):
            now = time.time()
            if now < self.cat_until: return self.cat_mood
            if now < self.dance_until: return "play"
            if now < self.mood_until and self.mood == "panic": return "scared"
            if not self.panel and now - self.last_talk > 240 and not self.senses.claude_works: return "sleep"
            return "blink" if self.closed else "sit"

        def cat(self, mood, seconds): self.cat_mood, self.cat_until = mood, time.time() + seconds; self.animate(seconds + .1)

        def on_kitty(self, x, y): return abs(x - KITTY[0]) < 32 and 0 <= KITTY[1] - y < 66

        def pet(self):
            fresh = time.time() > self.cat_until; self.cat("purr", 3)
            if not self.panel and (fresh or random.random() < .3): self.say(self.line("kitty"), "happy")

        def set_input(self):
            """Only she, her kitty, her buttons and the puzzle take clicks; the rest of the window lets them through."""
            region = cairo.Region(cairo.RectangleInt(SPRITE[0] - 54, SPRITE[1] - look.HEIGHT, 108, look.HEIGHT))
            region.union(cairo.RectangleInt(KITTY[0] - 32, KITTY[1] - 66, 64, 66))
            if self.panel: region.union(cairo.RectangleInt(*PANEL, panels.W, panels.H))
            elif self.choices: region.union(cairo.RectangleInt(*map(int, self.bubble)))
            self.input_shape_combine_region(region)

        def animate(self, seconds):
            """Redraw at 30 fps for a moment. Otherwise she only redraws to blink."""
            self.animate_until = max(self.animate_until, time.time() + seconds)
            if not self.animating:
                self.animating = True; GLib.timeout_add(33, self.frame)

        def frame(self):
            self.queue_draw(); self.animating = time.time() < self.animate_until
            return self.animating

        def bounce(self): self.bounce_from = time.time(); self.waving = False; self.animate(1.5)
        def dance(self, seconds=4): self.waving = False; self.dance_until = time.time() + seconds; self.animate(seconds + .1)
        def wave(self): self.bounce(); self.waving = True

        def blink(self):
            def opened(): self.closed = False; self.queue_draw(); return False
            self.closed = True; self.queue_draw(); GLib.timeout_add(140, opened)
            if random.random() < .08 and not self.locked and self.kitty_mood() != "sleep":      # about once a minute
                self.cat("play", 4) if random.random() < .4 else self.animate(2.1)       # chases a butterfly, or just swings her tail
            GLib.timeout_add(random.randint(2500, 7000), self.blink)
            return False

        # -- talking
        def say(self, message, mood="calm", choices=False):
            """message: a line, or a tuple of lines to say one after the other."""
            if isinstance(message, tuple):
                message, rest = message[0], message[1:]
                if rest:
                    def more():
                        if self.last_talk == mine and not self.panel and not self.leaving: self.bounce(); self.say(rest, mood, choices)
                        return False
                    GLib.timeout_add(int(1700 + len(message) * 45), more)
            seconds = 3 + len(message) * .055 + 3 * choices; now = time.time()
            self.message, self.message_until, self.mood, self.mood_until, self.last_talk = message, now + seconds, mood, now + seconds, now
            self.choices, self.hot, self.bubble = choices, {}, (0, 0, 0, 0); self.set_input()
            mine = now; self.queue_draw(); GLib.timeout_add(int(seconds * 1000) + 50, self.quiet)

        def quiet(self):
            if time.time() >= self.message_until: self.choices = False; self.hot = {}; self.set_input()
            self.queue_draw(); return False

        def remark(self, lines, mood="calm", pause=120):
            """Something she says on her own: not during a puzzle, do not disturb, or too often."""
            if self.panel or self.leaving or self.locked or time.time() - self.last_talk < pause: return False
            try:
                if subprocess.run(["dunstctl", "is-paused"], capture_output=True, text=True, timeout=1).stdout.strip() == "true": return False
            except (OSError, subprocess.TimeoutExpired): pass
            self.say(self.line(lines), mood); self.bounce(); return True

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
                load = 1 - (idle - self.cpu[1]) / (total - self.cpu[0]); self.sweat = self.sweat + 1 if load > .8 else 0
                if self.sweat == 3: self.remark("busy", "panic", 600)
            self.cpu = total, idle
            level, ac = self.power()
            if ac and not self.on_ac: self.warned = False; self.remark("plugged", "happy", 20)
            if not ac and level <= 25 and not self.warned: self.warned = self.remark("low", "panic", 10)
            self.on_ac = ac
            now = time.time()
            if subprocess.run(["pgrep", "-x", "hyprlock"], capture_output=True).returncode == 0:
                self.locked = self.locked or now; return True
            if self.locked:
                away, self.locked, self.last_break = now - self.locked, 0, now; self.senses.rest()
                if self.missed: self.remark("claude_missed", "happy", 0)
                elif away > 120: self.remark("back", "happy", 0)
                self.missed = False; return True
            self.notice(self.senses.tick(now))
            if now - self.last_break > 3600:
                if self.remark("stretch", "happy"): self.last_break = now
            elif random.random() < 5 / 1500: self.remark("mumble", pause=600)   # about every 25 minutes
            return True

        def notice(self, seen):
            """Comments on something from senses.py."""
            if not seen: return
            kind, mood, pause = seen; finished = kind in ("claude_done", "claude_long")
            if finished and self.locked: self.missed = True
            elif self.remark(kind, mood, pause) and finished: self.dance(2.5)

        def event(self, name, data):
            """An event from Hyprland's socket."""
            now, seen = time.time(), None; window, _, rest = data.partition(",")
            if name == "openwindow":
                _workspace, cls, title = (rest.split(",", 2) + ["", ""])[:3]; seen = self.senses.opened(window, cls, title, now)
                if not seen: self.opened(cls)
            elif name == "windowtitlev2": seen = self.senses.title(window, rest, now)
            elif name == "closewindow": self.senses.closed(window)
            elif name == "activewindow": seen = self.senses.focused(window, now)      # here the first field is the class
            self.notice(seen); self.queue_draw(); return False

        def opened(self, app):
            for part, chance, lines in APPS:
                if part in app.lower():
                    if random.random() < chance: self.remark(lines, "happy", 180)
                    return

        # -- games: what the panels ask for
        def open(self, kind):
            if kind == "hack": panel = HackPanel(self, self.level, self.best)
            else:
                now = self.panel.z.ident if self.panel and self.panel.kind == "chess" else None
                fresh = [p for p in self.puzzles if p[0] not in self.seen and p[0] != now]
                if not fresh: self.seen = []; fresh = self.puzzles      # solved them all: start over
                fresh.sort(key=lambda p: abs(int(p[3]) - self.chess)); panel = ChessPanel(self, random.choice(fresh[:12]), self.chess)
            if self.panel: panel.mouse = self.panel.mouse
            self.panel, self.mood_until, self.message_until, self.choices = panel, 0, 0, False
            shell.gtk_layer_set_layer(self.ptr, 3); shell.gtk_layer_set_keyboard_mode(self.ptr, 1)   # keyboard is ours
            self.set_input(); self.queue_draw(); GLib.timeout_add(100, self.tick, panel)

        def tick(self, panel):
            if self.panel is not panel or panel.result: return False
            panel.tick(); self.queue_draw(); return True

        def close(self):
            kind = self.panel.result and self.outcome
            self.panel = None; self.mood_until = 0
            shell.gtk_layer_set_layer(self.ptr, 2); shell.gtk_layer_set_keyboard_mode(self.ptr, 0)
            self.say(self.line(kind or "retreat"), "calm" if kind in (None, "lose") else "happy")

        def line(self, kind):
            """A line of this kind (or from this list). None repeats before all of them were used."""
            lines = LINES[kind] if isinstance(kind, str) else kind; bag = self.bags.setdefault(lines[0], [])
            if not bag: bag.extend(random.sample(lines, len(lines)))
            return bag.pop()

        def hint(self, stage): return LINES["hint"][stage - 1]
        def react(self, mood, seconds):
            self.mood, self.mood_until = mood, time.time() + seconds; GLib.timeout_add(int(seconds * 1000) + 30, lambda: self.queue_draw() or False)

        def later(self, ms, function):
            """Run it later, unless the panel is gone by then."""
            panel = self.panel_of(function)
            def go():
                if self.panel is panel: function(); self.queue_draw()
                return False
            GLib.timeout_add(ms, go)

        @staticmethod
        def panel_of(function): return function.__self__

        def finished(self, kind, level=None, puzzle=None, clean=False):
            """Records the result. Returns the change in chess rating."""
            before = self.chess; self.outcome = "retreat" if kind == "shown" else kind
            if kind in ("win", "perfect"): self.level = level + 1; self.best = max(self.best, level)
            elif kind == "lose": self.level = max(1, level - 1)
            else: self.chess = max(400, min(2200, self.chess + (40 if clean else -20))); self.seen.append(puzzle)
            self.save(); self.react("panic" if kind == "lose" else "happy", 600); self.dance() if kind in ("perfect", "chesswin") else self.bounce()
            return self.chess - before

        def save(self):
            try:
                STATE.parent.mkdir(parents=True, exist_ok=True)
                STATE.write_text(json.dumps({"best": self.best, "chess": self.chess, "seen": self.seen}))
            except OSError: pass

        def leave(self, line="bye"):
            """Say goodbye, fade out and stop."""
            if self.leaving: return
            if self.panel: self.close()
            self.wave(); self.say(self.line(line), "happy"); self.leaving = time.time()
            self.animate(1.8); GLib.timeout_add(1750, Gtk.main_quit)

        # -- input
        def on_key(self, _w, event):
            if self.panel: self.press(KEYS.get(event.hardware_keycode) or Gdk.keyval_name(event.keyval))
            return True

        def press(self, key):
            if not self.panel: return
            if key == "Escape": self.close()
            elif key in ("Tab", "ISO_Left_Tab"): self.open("hack" if self.panel.kind == "chess" else "chess")
            else: self.panel.press(key)
            self.queue_draw()

        def point(self, event):
            self.mouse = event.x, event.y; return event.x - PANEL[0], event.y - PANEL[1]

        def on_click(self, _w, event):
            if event.type != Gdk.EventType.BUTTON_PRESS or self.leaving: return True
            x, y = self.point(event); on_panel = self.panel and inside((0, 0, panels.W, panels.H), x, y)
            chosen = next((k for k, r in self.hot.items() if inside(r, *self.mouse)), None) if not self.panel else None
            if on_panel:
                if event.button in (1, 3): self.panel.mouse_down(x, y, event.button == 3)
            elif event.button == 3: self.leave("gone")
            elif event.button == 1 and not chosen and self.on_kitty(*self.mouse): self.pet()
            elif self.panel or event.button != 1: pass
            elif chosen: self.open(chosen)
            else: self.poke()
            self.queue_draw(); return True

        def poke(self):
            if time.time() < self.dizzy_until: return
            now = time.time(); self.pokes = [t for t in self.pokes if now - t < 4] + [now]; self.bounce()
            if len(self.pokes) >= 6:
                self.pokes = []; self.dizzy_until = now + 4; self.animate(4.1); self.say(self.line("dizzy"), "panic")
            else: self.say(self.line("poke"), random.choice(("happy", "calm")), choices=True)

        def on_motion(self, _w, event):
            x, y = self.point(event)
            if self.panel: self.panel.mouse_move(x, y, bool(event.state & Gdk.ModifierType.BUTTON1_MASK))
            hand = self.panel.over_button() if self.panel else any(inside(r, *self.mouse) for r in self.hot.values())
            hand = hand or self.on_kitty(*self.mouse)
            if hand != self.hand:
                self.hand = hand; self.get_window().set_cursor(Gdk.Cursor.new_from_name(self.get_display(), "pointer" if hand else "default"))
            if self.panel or self.choices: self.queue_draw()
            return True

        def on_release(self, _w, event):
            if self.panel and event.button == 1: self.panel.mouse_up(*self.point(event)); self.queue_draw()
            return True

        def on_leave(self, *_):
            self.mouse = (-1, -1)
            if self.panel and not getattr(self.panel, "drag", None): self.panel.mouse = (-1, -1)
            self.queue_draw(); return False

        def command(self, text):
            word, _, rest = text.partition(" ")
            if self.leaving: return False
            if word in ("toggle", "quit"): self.leave()
            elif word in ("hack", "chess"):
                self.close() if self.panel and self.panel.kind == word else self.open(word)
            elif word == "say" and rest: self.bounce(); self.say(rest[:300], "happy")
            elif word == "key": self.press(rest)
            elif word == "dance": self.dance(); self.say(self.line("dance"), "happy")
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
                name, _, data = line.rstrip("\n").partition(">>")
                if name in ("openwindow", "closewindow", "windowtitlev2", "activewindow"): GLib.idle_add(diana.event, name, data)
        GLib.idle_add(Gtk.main_quit)       # Hyprland is gone

    try:                                   # windows that were open before her
        for w in json.loads(subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, timeout=2).stdout):
            diana.senses.opened(w["address"].removeprefix("0x"), w["class"], w["title"], time.time())
    except (OSError, ValueError, subprocess.TimeoutExpired): pass

    for job in (listen, hyprland): threading.Thread(target=job, daemon=True).start()
    if first_command in ("hack", "chess"): diana.open(first_command)
    Gtk.main()
    SOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    args = " ".join(sys.argv[1:])
    if args in ("-h", "--help"): print(__doc__)
    elif args and send(args): pass
    elif args in ("", "toggle", "hack", "chess"): run(args)
    else: sys.exit("Diana isn't here. Start her with: diana.py")
