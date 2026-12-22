#!/usr/bin/env bash
# date in the bar's timezone ("timezone" in waybar's config), or the system's if none is set. clock.sh +FORMAT
zone=$(sed -n 's/^[^/]*"timezone": *"\([^"]*\)".*/\1/p' ~/.config/waybar/config.jsonc | head -n1)
[[ -n $zone ]] && export TZ=$zone
exec date "$@"
