#!/usr/bin/env bash
# Bar cat. cat.sh → its mood as waybar JSON, every few seconds | cat.sh pet → pet it
# Naps when the CPU is idle, panics when it is busy, and begs for the charger.

run=$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE
say() { notify-send -a cat "$@"; }

if [[ $1 == pet ]]; then
    lines=("Purrrr." "Your tests pass. Probably." "Have you tried turning it into a box?"
           "I sat on your keyboard. You're welcome." "git push --furce" "Drink some water, human."
           "It's always DNS." "I knocked your container off the table." "Five more minutes of nap."
           "Works on my mat." "No bugs here. I ate them.")
    say -u low -t 3000 "ฅ^•ﻌ•^ฅ" "${lines[RANDOM % ${#lines[@]}]}"
    exit
fi

# waybar runs one copy per monitor: the first does the work, the others repeat its answer
exec 9>"$run/cat.lock"
flock 9
if [[ -s $run/cat-out ]] && (($(date +%s%3N) - $(date -r "$run/cat-out" +%s%3N) < 3000)); then
    cat "$run/cat-out"
    exit
fi

# CPU use since the last call
read -r _ user nice system idle iowait irq softirq steal _ </proc/stat
total=$((user + nice + system + idle + iowait + irq + softirq + steal)); idle=$((idle + iowait))
read -r old_total old_idle 2>/dev/null <"$run/cat-cpu" || { old_total=0; old_idle=0; }
echo "$total $idle" >"$run/cat-cpu"
spent=$((total - old_total)); cpu=$((spent > 0 ? 100 * (spent - idle + old_idle) / spent : 0))

battery=$(cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n1)
state=$(cat /sys/class/power_supply/BAT*/status 2>/dev/null | head -n1)

if [[ $state == Discharging && ${battery:-100} -le 20 ]]; then
    face="(=ㅠ_ㅠ=)" mood=hungry tip="$battery% battery. Feed me the charger."
    # Beg at 20%, 10% and 5%, once each
    level=20; ((battery <= 10)) && level=10; ((battery <= 5)) && level=5
    if [[ $(cat "$run/cat-begged" 2>/dev/null) != "$level" ]]; then
        echo $level >"$run/cat-begged"
        case $level in
            20) say -t 10000 "$battery% battery" "The cat noticed an empty bowl. Plug in the charger?" ;;
            10) say -u critical "$battery% battery" "Meow. MEOW. Charger. Now." ;;
            5)  say -u critical "$battery% battery" "Tell my kittens I loved them. Save your work." ;;
        esac
    fi
else
    rm -f "$run/cat-begged"
    if ((cpu >= 70)); then   face="(=ⓛДⓛ=)" mood=panic tip="CPU at $cpu%. Everything is on fire."
    elif ((cpu >= 25)); then face="(=•̀ω•́=)" mood=busy  tip="CPU at $cpu%. Hunting."
    elif ((cpu >= 8)); then  face="(=^･ω･^=)" mood=happy tip="CPU at $cpu%. Content."
    else                     face="(=－ω－=) zzz" mood=nap tip="CPU at $cpu%. Napping."
    fi
fi
printf '{"text": "%s", "class": "%s", "tooltip": "%s"}\n' "$face" "$mood" "$tip" | tee "$run/cat-out"
