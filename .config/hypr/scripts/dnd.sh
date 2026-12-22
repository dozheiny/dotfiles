#!/usr/bin/env bash
# dnd.sh toggle → pause/resume notifications | dnd.sh status → bell in the bar
case $1 in
    toggle)
        dunstctl set-paused toggle
        pkill -RTMIN+8 -x waybar
        ;;
    status)
        if [[ $(dunstctl is-paused) == true ]]; then
            printf '{"text": "\\uf1f6", "class": "paused", "tooltip": "Notifications paused, %s waiting"}\n' "$(dunstctl count waiting)"
        else
            echo '{"text": "\uf0f3", "class": "on", "tooltip": "Notifications\nRight click: do not disturb"}'
        fi
        ;;
esac
