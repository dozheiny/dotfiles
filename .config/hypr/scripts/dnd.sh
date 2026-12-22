#!/usr/bin/env bash
# dnd.sh toggle → pause/resume notifications | dnd.sh status → waybar module (empty = hidden)
case $1 in
    toggle)
        dunstctl set-paused toggle
        pkill -RTMIN+8 -x waybar
        ;;
    status)
        if [[ $(dunstctl is-paused) == true ]]; then
            printf '{"text": "\\uf1f6", "tooltip": "Notifications paused, %s waiting"}\n' "$(dunstctl count waiting)"
        else
            echo '{"text": ""}'
        fi
        ;;
esac
