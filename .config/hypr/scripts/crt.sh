#!/usr/bin/env bash
# Pretend this is 1985. Press again to come back.
if [[ $(hyprctl getoption decoration:screen_shader -j | jq -r .str) == *crt.frag ]]; then
    hyprctl -q keyword decoration:screen_shader "[[EMPTY]]"
else
    hyprctl -q keyword decoration:screen_shader "$(realpath "$(dirname "$0")/../shaders/crt.frag")"
fi
