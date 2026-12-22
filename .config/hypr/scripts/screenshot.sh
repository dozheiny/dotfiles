#!/usr/bin/env bash
# region-edit: select → annotate in swappy | region: select → file + clipboard | screen: focused monitor → file + clipboard

dir="$HOME/Pictures/Screenshots"
file="$dir/Screenshot From $(date '+%Y-%m-%d %H-%M-%S').png"
mkdir -p "$dir"

case $1 in
    region-edit)
        geom=$(slurp -d) || exit 0
        grim -g "$geom" - | swappy -f -
        ;;
    region)
        geom=$(slurp -d) || exit 0
        grim -g "$geom" "$file"
        ;;
    screen)
        output=$(hyprctl activeworkspace -j | jq -r .monitor)
        grim -o "$output" "$file"
        ;;
esac

if [[ -f $file ]]; then
    wl-copy <"$file"
    # Waits for a click on the popup, then opens what was asked for.
    # dunstify, because notify-send 0.8.8 thinks dunst can't do actions.
    case $(dunstify -a screenshot -i "$file" -A default,Open -A edit,Annotate -A folder,"Show in folder" \
        "Screenshot saved" "Copied to clipboard. Click to open") in
        default) xdg-open "$file" ;;
        edit)    swappy -f "$file" ;;
        folder)  nautilus --select "$file" ;;
    esac
fi
