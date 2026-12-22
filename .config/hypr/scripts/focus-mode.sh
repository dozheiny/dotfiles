#!/usr/bin/env bash
# Focus mode: no animations/blur/shadows/gaps, notifications held back. Press again to undo.
# Restores the saved values instead of running `hyprctl reload`, because a reload
# re-enables the laptop panel for a moment (see monitors.sh).

state=$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/focus-mode
options=(animations:enabled decoration:blur:enabled decoration:shadow:enabled
         decoration:rounding general:gaps_in general:gaps_out general:border_size)
focused=(0 0 0 0 0 0 1)

current() { hyprctl getoption "$1" -j | jq -r '.custom // .int // .float // .str'; }
bar() { pkill -RTMIN+8 -x waybar; }

# A config reload also ends focus mode, so trust the live value, not just the file
if [[ -f $state && $(current animations:enabled) == 0 ]]; then
    batch=
    while IFS='=' read -r name value; do
        if [[ $name == dunst ]]; then paused=$value; else batch+="keyword $name $value;"; fi
    done <"$state"
    rm -f "$state"
    hyprctl -q --batch "$batch"
    dunstctl set-paused "$paused"
    notify-send -a hyprland -u low -t 1500 "Focus mode off"
else
    # State left over from a config reload: notifications are still paused by us,
    # so keep the original value from then
    paused=$(sed -n 's/^dunst=//p' "$state" 2>/dev/null)
    paused=${paused:-$(dunstctl is-paused)}
    batch=
    {
        for i in "${!options[@]}"; do
            echo "${options[i]}=$(current "${options[i]}")"
        done
        echo "dunst=$paused"
    } >"$state"
    for i in "${!options[@]}"; do batch+="keyword ${options[i]} ${focused[i]};"; done
    hyprctl -q --batch "$batch"
    dunstctl set-paused true
fi
bar
