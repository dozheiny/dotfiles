#!/usr/bin/env bash
# Notification history: newest first, Enter shows one again, last row clears them all
history=$(dunstctl history | jq -c '.data[0]')
if [[ $history == "[]" ]]; then
    notify-send -a hyprland -u low -t 1500 "No notifications"
    exit
fi

# Two lines per row, separated by \x0f. Dunst's timestamps are microseconds since boot.
rows=$(jq -rj --argjson now "$(awk '{print int($1)}' /proc/uptime)" '
    def clean: gsub("<[^>]*>"; "") | gsub("\\s+"; " ")
        | gsub("&lt;"; "<") | gsub("&gt;"; ">") | gsub("&quot;"; "\"") | gsub("&(apos|#39);"; "\u0027") | gsub("&amp;"; "&");
    def esc: gsub("&"; "&amp;") | gsub("<"; "&lt;") | gsub(">"; "&gt;");
    def ago: ($now - .timestamp.data / 1000000) | if . < 60 then "now"
        elif . < 3600 then "\(. / 60 | floor)m ago"
        elif . < 86400 then "\(. / 3600 | floor)h ago"
        else "\(. / 86400 | floor)d ago" end;
    .[] | "<span font_family=\"Ubuntu Sans\"><b>\(.summary.data | clean | .[:60] | esc)</b>  <span size=\"small\" foreground=\"#8a979e\">\(.appname.data | esc), \(ago)</span>\n<span size=\"small\">\(.body.data | clean | .[:90] | esc)</span></span>\u000f"' <<<"$history")

i=$(printf '%s%s' "$rows" "<span foreground='#e5737a'>Clear all</span>" |
    rofi -dmenu -i -markup-rows -sep '\x0f' -eh 2 -format i -p $'\uf0f3 ' \
        -theme-str 'window { width: 620px; } element { children: [ element-text ]; } element-text { font: "Vazirmatn 12"; } listview { lines: 6; }') || exit 0
[[ $i -ge 0 ]] || exit 0

if ((i == $(jq length <<<"$history"))); then
    dunstctl history-clear
else
    dunstctl history-pop "$(jq -r ".[$i].id.data" <<<"$history")"
fi
