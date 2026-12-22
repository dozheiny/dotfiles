#!/usr/bin/env bash
# Window switcher across all workspaces and screens, most recently used first
list=$(hyprctl clients -j | jq -c '[.[] | select(.mapped and .focusHistoryID != 0)] | sort_by(.focusHistoryID)')
[[ $list == "[]" ]] && exit 0

# rofi entry: text, then \0icon\x1f<icon name>
i=$(jq -r '.[] | [(.workspace.name | sub("^special:"; "")), .class, .title] | map(gsub("[\\t\\n]"; " ")) | @tsv' <<<"$list" |
    while IFS=$'\t' read -r workspace class title; do
        printf '%-6s %s\0icon\x1f%s\n' "$workspace" "${title:-$class}" "$class"
    done | rofi -dmenu -i -p $'\uf002 ' -format i -theme-str 'window { width: 760px; }') || exit 0

[[ $i -ge 0 ]] && hyprctl -q dispatch focuswindow "address:$(jq -r ".[$i].address" <<<"$list")"
