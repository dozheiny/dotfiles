#!/usr/bin/env bash
# Screen magnifier around the cursor: zoom.sh in | out | toggle
now=$(hyprctl getoption cursor:zoom_factor -j | jq .float)
case $1 in
    in)     expr='[. * 1.2, 8] | min' ;;
    out)    expr='[. / 1.2, 1] | max' ;;
    toggle) expr='if . > 1.01 then 1 else 2 end' ;;
    *)      exit 1 ;;
esac
hyprctl -q keyword cursor:zoom_factor "$(jq "$expr" <<<"$now")"
