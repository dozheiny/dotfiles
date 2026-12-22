#!/usr/bin/env bash
# Command palette: every described keybind, searchable. Enter runs the selected one.
# keys.sh --print lists them in the terminal.
binds=$(hyprctl binds -j | jq -c '
    def mods: . as $m | [[64, "Super"], [4, "Ctrl"], [8, "Alt"], [1, "Shift"]]
        | map(select((($m / .[0]) | floor) % 2 == 1) | .[1]);
    def key: {"mouse:272": "Left drag", "mouse:273": "Right drag", "mouse_down": "Scroll down",
              "mouse_up": "Scroll up", "slash": "/", "grave": "`", "equal": "=", "minus": "-"}[.] // .;
    [.[] | select(.has_description) | . + {keys: ((.modmask | mods) + [.key | key] | join(" + "))}]')

lines=$(jq -r '.[] | [.description, .keys] | @tsv' <<<"$binds" |
    while IFS=$'\t' read -r text keys; do printf '%-38s %s\n' "$text" "$keys"; done)
[[ $1 == --print ]] && { echo "$lines"; exit; }

i=$(rofi -dmenu -i -p $'\uf002 ' -format i \
    -theme-str 'window { width: 760px; } listview { lines: 14; } element { children: [ element-text ]; } element-text { font: "JetBrainsMono Nerd Font 11"; }' \
    <<<"$lines") || exit 0
[[ $i -ge 0 ]] || exit 0

IFS=$'\t' read -r dispatcher arg < <(jq -r ".[$i] | [.dispatcher, .arg] | @tsv" <<<"$binds")
case $dispatcher in
    mouse) ;;                                              # drags need a real mouse
    exit)  notify-send -a hyprland "Not run from here" "Use Super + Shift + M to log out" ;;
    *)     hyprctl -q dispatch -- "$dispatcher" "$arg" ;;
esac
