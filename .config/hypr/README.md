# Hyprland setup

Written for Hyprland 0.53 (hyprlang config). `Super + /` shows every shortcut on
screen: type to search, Enter runs the selected one.

## Keybindings

### Apps

| Keys | Action |
|---|---|
| `Super + /` | Show all shortcuts |
| `Super + Return` | Terminal (kitty) |
| ``Super + ` `` | Dropdown terminal, keeps running while hidden |
| `Super + E` | Files |
| `Super + B` | Browser |
| `Super + D` | App launcher |
| `Super + W` | Switch to any window on any workspace |
| `Super + Shift + V` | Clipboard history |
| `Super + Shift + C` | Pick a color (copied to the clipboard) |

### Windows

| Keys | Action |
|---|---|
| `Super + Q` | Close |
| `Super + V` | Float or tile |
| `Super + F` | Fullscreen |
| `Super + Shift + F` | Maximize, keeps the bar |
| `Super + C` | Center a floating window |
| `Super + Y` | Pin a floating window on every workspace |
| `Super + P` | Pseudo-tile |
| `Super + J` | Flip the split direction |
| `Super + arrows` | Move focus |
| `Super + Shift + arrows` | Move the window, also in and out of tab groups |
| `Super + Ctrl + arrows` | Resize |
| `Super + left drag` / `right drag` | Move / resize with the mouse |
| `Alt + Tab` | Last used window |
| `Super + U` | Window that wants attention, or the last one |

### Tabs

New windows open as tabs while a tab group is focused.

| Keys | Action |
|---|---|
| `Super + G` | Tab group on or off |
| `Super + Alt + ←/→` | Previous / next tab |
| `Super + Shift + G` | Take the window out of its group |
| `Super + Ctrl + G` | Lock the group, so new windows stay out |

### Workspaces

| Keys | Action |
|---|---|
| `Super + 1…0` | Go to workspace 1–10 |
| `Super + Shift + 1…0` | Move the window to workspace 1–10 |
| `Super + Tab` | Previous workspace |
| `Super + scroll` | Next / previous workspace |
| `Super + O` | Move the workspace to the other monitor |
| `Super + S` | Scratchpad |
| `Super + Shift + S` | Send the window to the scratchpad |

### Session and notifications

| Keys | Action |
|---|---|
| `Super + L` | Lock |
| `Super + M` | Power menu |
| `Super + Shift + M` | Log out immediately |
| `Super + Shift + W` | Restart the bar |
| `Super + N` | Notification history: Enter shows one again |
| `Super + A` | Buttons and links of the newest notification |
| `Super + Shift + N` | Close all notifications |
| `Super + Alt + N` | Do not disturb |
| `Super + Space` | Switch the keyboard between EN and FA |

### Screen

| Keys | Action |
|---|---|
| `Print` | Screenshot a region and annotate it |
| `Ctrl + Print` | Screenshot a region |
| `Shift + Print` | Screenshot the current monitor |
| `Super + Z` | Magnifier at 2x, on or off |
| `Super + =` / `Super + -` | Zoom in / out |
| `Super + F1` | Focus mode: no animations, blur, shadows, gaps or notifications |
| `Super + F2` | Retro CRT screen |
| `Super + F3` | Call Diana, or send her away |
| `Super + H` | Hack something with Diana |
| `Super + Shift + H` | Chess puzzle with Diana |

The volume, microphone, brightness and media keys work too, also while locked.

### Touchpad

| Gesture | Action |
|---|---|
| 3 fingers left / right | Switch workspace |
| 3 fingers down | Dropdown terminal |
| 3 fingers up | Window switcher |
| 4 fingers up | Maximize |

## Diana

A tiny android who lives in the bottom right corner, a fan-made companion inspired by
Pragmata. Left click to talk and pick a game, right click to make her disappear.
Her hologram kitty sits next to her: click it to pet it. It naps, chases a butterfly now and
then, and dances along.

- **Hacking:** reach ◎ before the time runs out, collect every ◆ for a perfect run, avoid the
  ✕ firewalls. Use the arrows, or drag. The clock starts with your first move. `Backspace`
  or right click undoes a step, `R` starts over, `N` gives a new grid.
- **Chess:** find the best move. Drag or click a piece, or use the arrows and Enter. `H` gives
  a hint (piece, square, then the solution), `S` shows the solution, `N` skips. Your rating
  picks the next puzzle: +40 for a clean solve, -20 with help or mistakes, skipping is free.
  427 puzzles from [Lichess](https://database.lichess.org) (CC0).

`Tab` switches between the two, `Esc` leaves.

She reacts to what you do: apps you open, commands in the terminal (`git push`, `docker`,
`sudo`...), file types in your editor, 25 minutes of focus, too much window hopping, a busy
CPU, the battery, and coming back after a lock. While Claude Code works she thinks along,
and she dances when it stops and it's your turn, or tells you after you unlock the screen.
Click her six times quickly and she gets dizzy. From a terminal, `diana.py dance`
makes her dance and `diana.py say "hello"` makes her talk. To keep her from starting at login,
remove her `exec-once` line.

She learns this from window titles, `/proc/stat`, the battery and whether hyprlock runs.
Nothing leaves the computer, and only the puzzle records are stored. She is quiet during
do not disturb. All her lines are in `diana/lines.py`, so add your own.

## Files

| File | Purpose |
|---|---|
| `hyprland.conf` | Main config: monitors, autostart, look, input, keybindings, window rules |
| `colors.conf` | Color palette (`$accent`, `$bg`, ...) |
| `wallpaper/` | The wallpaper, and `draw.py`, which draws it: `draw.py OUT.png [WIDTH]`. `snow-night-lock.jpg` is a smaller copy that loads faster, for the lock screen |
| `hypridle.conf` | Dim at 2.5 min, lock at 5, screen off at 5.5, suspend at 15 on battery only |
| `hyprlock.conf`, `hyprpaper.conf` | Lock screen, wallpaper. The lock screen also shows whether Claude is done, the battery, and a line from Diana (`"lock"` in `diana/lines.py`) |
| `install-deps.sh` | Installs the packages this setup uses (Ubuntu) |
| `diana/diana.py` | Diana. `look.py` draws her, `kitty.py` her kitty, `panels.py` has the two games, `lines.py` everything she says, `senses.py` what she notices, `chessboard.py` knows the chess rules, `puzzles.txt` has the puzzles |
| `shaders/crt.frag` | The CRT effect. Static, so it doesn't force constant redraws |

| Script | Purpose |
|---|---|
| `keys.sh` | The `Super + /` list. `keys.sh --print` prints it in a terminal |
| `windows.sh` | Window switcher |
| `bar-feed.py` | The bar's Claude star and song. The star turns while Claude Code works, says "Your turn" when it stops, and a click goes to its window (or starts Claude) |
| `idle-sleep.sh` | Sleep when idle on battery, but not while Claude Code works (unless the battery is at 20% or less) |
| `clock.sh` | The time for the lock screen, in the timezone set in the waybar config |
| `bar.sh` | Runs waybar and restarts it after a crash |
| `focus-mode.sh`, `zoom.sh`, `crt.sh` | Toggles for the keys above |
| `notifications.sh` | Notification history, also opened by the bell in the bar |
| `dnd.sh` | Do not disturb, and the bell in the bar (right click it) |
| `cat.sh` | The bar cat: naps, hunts or panics with CPU load, begs for the charger at 20, 10 and 5% |
| `monitors.sh` | Turns the laptop panel on or off depending on what is connected |
| `clipboard.sh`, `osd.sh`, `screenshot.sh` | Clipboard history, volume and brightness popups, screenshots |

## Changing things

**Colors.** A snowy night everywhere: background `#14181b`, text `#e4ebee`, ice blue accent `#9cc3d5`. Each program keeps its own copy:
`colors.conf` and `hyprlock.conf` here, `waybar/style.css`, `dunst/dunstrc`, `rofi/config.rasi`, `wlogout/style.css`,
`kitty/snow.conf` (used in Hyprland only) and `diana/panels.py`. Apps get the closest system theme, Yaru blue (set in `hyprland.conf`).

Bind with `bindd`, which takes a description, so the shortcut shows up in `Super + /`.
Descriptions can't contain commas:

    bindd = $mainMod, T, Open Telegram, exec, telegram-desktop

Hyprland reloads when `hyprland.conf` is saved; `hyprctl configerrors` shows mistakes.
Two binds on the same keys both run, so check the list for a free one first.
