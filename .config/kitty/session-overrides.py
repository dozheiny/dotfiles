# Per-desktop kitty overrides, pulled in by `geninclude` at the end of kitty.conf.
# Hyprland: the winter colours in snow.conf.
# XFCE (macOS look): keep the window title bar so it gets the traffic-light buttons.
import os

desktop = os.environ.get("XDG_CURRENT_DESKTOP", "").upper()
if desktop == "XFCE":
    print("hide_window_decorations no")
elif desktop == "HYPRLAND":
    with open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "snow.conf")) as palette:
        print(palette.read())
