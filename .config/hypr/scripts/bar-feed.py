#!/usr/bin/env python3
"""Live texts for the bar, as waybar JSON.

bar-feed.py claude → a star that turns while Claude Code works in a terminal
bar-feed.py go     → jump to Claude's window, or start Claude if there is none
bar-feed.py music  → the song that is playing
bar-feed.py status → one line about Claude for the lock screen
bar-feed.py diana  → something Diana says on the lock screen
"""
import html, json, os, random, select, socket, subprocess, sys, time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "../diana"))
from lines import LINES
from senses import claude_state

TERMINALS = ("kitty", "dropdown-term", "alacritty", "foot")
STAR = "✢✳✶✻✽✻✶✳"                                                  # the spinner Claude Code uses
FRAME = .35                                                          # seconds per frame: slow, to spare the battery
DOING = ("Pondering", "Brewing", "Tinkering", "Noodling", "Simmering", "Conjuring", "Puzzling", "Percolating",
         "Cooking", "Musing", "Scheming", "Untangling", "Vibing", "Hatching", "Whisking")
last = None


def show(text, cls, tip):
    global last
    line = json.dumps({"text": text, "class": cls, "tooltip": tip})
    if line != last: print(line, flush=True); last = line


def clients():
    out = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True).stdout
    try: found = json.loads(out)
    except ValueError: return []
    return [c for c in found if c["class"].lower() in TERMINALS]


def lines_from(fd, *, timeout=None, rest=[b""]):
    """Complete lines waiting on fd; quits when waybar is gone or the source ends."""
    poll = select.poll(); poll.register(fd, select.POLLIN); poll.register(1, 0)
    ready = dict(poll.poll(None if timeout is None else timeout * 1000))
    if 1 in ready: sys.exit()
    if fd not in ready: return []
    data = os.read(fd, 65536)
    if not data: sys.exit()
    *lines, rest[0] = (rest[0] + data).split(b"\n")
    return [line.decode(errors="replace") for line in lines]


def star(shape): return f"<span font_family='DejaVu Sans' size='125%'>{shape}\ufe0e</span>"


def claude():
    sock = socket.socket(socket.AF_UNIX)
    sock.connect(f"{os.environ['XDG_RUNTIME_DIR']}/hypr/{os.environ['HYPRLAND_INSTANCE_SIGNATURE']}/.socket2.sock")
    state = {c["address"][2:]: claude_state(c["title"]) for c in clients()}       # terminal window → working, stopped or None
    unseen, focused = set(), next((c["address"][2:] for c in clients() if c["focusHistoryID"] == 0), None)
    while True:
        working = sum(s == "working" for s in state.values())
        if working:
            now = time.time()                                        # by the clock, so the bars on both screens agree
            word, shape = DOING[int(now / 40) * 7 % len(DOING)], STAR[int(now / FRAME) % len(STAR)]
            show(f"{star(shape)} {word if working == 1 else f'{working} at work'}…", "working", "Claude is working\nClick to go there")
        else:
            if unseen: show(f"{star('✻')} Your turn", "done", "Claude has stopped and waits for you\nClick to go there")
            elif "stopped" in state.values(): show(f"{star('✻')} Claude", "idle", "Claude is ready\nClick to go there")
            else: show(f"{star('✻')} Claude", "none", "Click to start Claude")
        for line in lines_from(sock.fileno(), timeout=FRAME if working else None):
            event, _, data = line.partition(">>")
            window, _, title = data.partition(",")
            if event == "openwindow":
                _, cls, title = title.split(",", 2)
                if cls.lower() in TERMINALS: state[window] = claude_state(title)
            elif event == "windowtitlev2" and window in state:
                new = claude_state(title)
                if state[window] == "working" and new == "stopped" and window != focused: unseen.add(window)
                elif new != "stopped": unseen.discard(window)
                state[window] = new
            elif event == "closewindow": state.pop(window, None); unseen.discard(window)
            elif event == "activewindowv2": focused = window; unseen.discard(window)


def go():
    found = [c for c in clients() if claude_state(c["title"])]
    if not found: return subprocess.Popen(["kitty", "--single-instance", "fish", "-lic", "claude"], start_new_session=True)
    # Claudes that wait for you first; clicking again goes to the next one
    found.sort(key=lambda c: (c["focusHistoryID"] == 0, claude_state(c["title"]) == "working", -c["focusHistoryID"]))
    subprocess.run(["hyprctl", "-q", "dispatch", "focuswindow", "address:" + found[0]["address"]])


def status():
    states = [claude_state(c["title"]) for c in clients()]
    if "working" in states: print("✻  Claude is still working")
    elif "stopped" in states: print("✻  Claude is waiting for you")
    else: print()


def diana(): print(html.escape(random.choice(LINES["lock"])))


def music():
    player = subprocess.Popen(["playerctl", "-F", "metadata", "--format", "{{status}}\t{{title}}\t{{artist}}\t{{playerName}}"],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        while True:
            for line in lines_from(player.stdout.fileno()):
                status, title, artist, name = (line.split("\t") + [""] * 4)[:4]
                if status not in ("Playing", "Paused") or not title: show("", "off", ""); continue
                text = f"{title} · {artist}" if artist else title
                if len(text) > 26: text = text[:25].rstrip() + "…"
                icon = "\uf001" if status == "Playing" else "\uf04c"
                show(f"{icon}  {html.escape(text)}", status.lower(),
                     html.escape(f"{title}\n{artist or name}") + "\nClick: play or pause  ·  Scroll: change song")
    finally: player.terminate()


if __name__ == "__main__":
    try: {"claude": claude, "go": go, "music": music, "status": status, "diana": diana}[sys.argv[1]]()
    except (BrokenPipeError, KeyboardInterrupt): os._exit(0)
