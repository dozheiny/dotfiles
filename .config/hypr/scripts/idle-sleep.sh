#!/usr/bin/env bash
# Sleep after a long idle time, on battery only. Waits while Claude Code works, because sleep freezes it
# and cuts its connection, but not below 20% battery. hypridle stops this script when you come back.
power=${POWER_DIR:-/sys/class/power_supply}
here=$(dirname "$(readlink -f "$0")")

claude_works() {
    [[ $("$here/bar-feed.py" status 2>/dev/null) == *working* ]] && return      # says so in a window title
    # In a hidden terminal tab: its session file was written to in the last 5 minutes (only the time is looked at)
    [[ -n $(find "$HOME/.claude/projects" -name '*.jsonl' -mmin -5 -print -quit 2>/dev/null) ]]
}

while [[ $(cat "$power/ADP0/online") == 0 ]]; do
    if (($(cat "$power/BAT0/capacity") <= 20)) || ! claude_works; then
        exec systemctl suspend
    fi
    sleep "${WAIT:-30}"
done
