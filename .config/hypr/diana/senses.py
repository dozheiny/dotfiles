"""What Diana notices about your work, from window titles only. Nothing is stored or sent."""
import random

from lines import COMMANDS, FILES

WORK = ("kitty", "jetbrains", "code", "alacritty", "foot")           # window classes that count as work
SHORT, LONG, WAIT = 20, 300, 240                                     # seconds Claude has to work for a comment


def claude_state(title):
    """Claude Code puts a turning symbol before its title while it works, and a star when it stops."""
    first = title[:1]
    if first == "✳": return "stopped"
    return "working" if first and (first in "◐◑◒◓" or "\u2801" <= first <= "\u28ff") else None


class Senses:
    """Feed it events; it answers with (kind or lines, mood, quiet seconds needed before) or None."""

    def __init__(self, rng=random):
        self.rng, self.classes, self.titles, self.claude = rng, {}, {}, {}      # claude: window -> [since, next "still working"]
        self.focus_since = None; self.focus_told = False; self.last_class = ""; self.hops = []

    @property
    def claude_works(self): return any(claude_state(self.titles.get(a, "")) == "working" for a in self.claude)

    def opened(self, window, cls, title, now):
        self.classes[window] = cls.lower(); return self.title(window, title, now)

    def closed(self, window):
        for known in (self.classes, self.titles, self.claude): known.pop(window, None)

    def title(self, window, title, now):
        old = self.titles.get(window); self.titles[window] = title; cls = self.classes.get(window, "")
        if title == old: return None
        state = claude_state(title)
        if state == "working":
            if window in self.claude: return None
            self.claude[window] = [now, now + WAIT]
            return ("claude_start", "happy", 90) if self.rng.random() < .6 else None
        if state == "stopped":
            if window not in self.claude: return None
            took = now - self.claude.pop(window)[0]
            return None if took < SHORT else ("claude_long" if took > LONG else "claude_done", "happy", 4)
        # Another title (a different terminal tab, for example) says nothing about Claude
        if "jetbrains" in cls or "code" in cls:
            for end, lines in FILES:
                if any(word.endswith(end) for word in title.split()): return (lines, "happy", 240) if self.rng.random() < .12 else None
        elif cls in ("kitty", "alacritty", "foot"):
            for start, chance, lines in COMMANDS:
                if title.startswith(start) and (start[-1] == " " or title[len(start):len(start) + 1] in ("", " ")):
                    return (lines, "happy", 90) if self.rng.random() < chance else None
        return None

    def focused(self, cls, now):
        """You switched to a window of this class."""
        cls = cls.lower(); changed, self.last_class = cls != self.last_class, cls
        working = any(w in cls for w in WORK)
        if working and self.focus_since is None: self.focus_since, self.focus_told = now, False
        if cls and not working: self.focus_since = None
        if changed and cls: self.hops = [t for t in self.hops if now - t < 20] + [now]
        if len(self.hops) >= 9: self.hops = []; return "hopping", "calm", 300
        return None

    def rest(self): self.focus_since = None; self.hops = []

    def tick(self, now):
        for window, times in self.claude.items():
            if now > times[1] and claude_state(self.titles.get(window, "")) == "working":
                times[1] = now + 2 * WAIT; return "claude_wait", "calm", 120
        if self.focus_since is not None and not self.focus_told and now - self.focus_since > 1500:
            self.focus_told = True; return "focus", "happy", 120
        return None
