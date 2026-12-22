#!/usr/bin/env bash
# Runs waybar and starts it again if it crashes (its music widget sometimes does).
exec 9>"$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/bar.lock"
flock -n 9 || exit 0                       # already looking after the bar

quick=0
while ((quick < 5)); do                    # give up if it keeps dying at once, for example on a config error
    began=$SECONDS
    waybar 9>&- && exit
    ((SECONDS - began < 5)) && ((quick++)) || quick=0
    sleep 1
done
notify-send -a hyprland "The bar keeps crashing" "Run waybar in a terminal to see why."
