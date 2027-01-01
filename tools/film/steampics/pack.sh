#!/bin/bash
# bash pack.sh <folder with the png files> <folder of the honest ones>: the twelve pictures for the page, JPEG of high quality, in the order of the shop
F=$1; H=$2; D=$(dirname "$0")/../../../docs/steam/screenshots-new; mkdir -p "$D"
python3 - "$F" "$H" "$D" <<'P'
import sys, glob; from PIL import Image
F, H, D = sys.argv[1:]
for n, (src, name) in enumerate([('elephants', 'elephants_break_the_line'), ('hillfort', 'siege_of_a_hill_fort'), ('monsoon', 'monsoon_lamps_in_the_windows'), ('town', 'great_town_of_the_fourth_age'), ('riverwar', 'war_on_the_river'), ('wall', 'siege_guns_open_the_wall'), ('village', 'first_village'), ('riders', 'riders_through_tall_grass'), ('=play_narmada_24', 'normal_play'), ('=map_whole', 'campaign_map'), ('=story_ahmednagar1', 'story_page'), ('=maker', 'map_builder')], 1):
    f = f'{H}/{src[1:]}.png' if src[0] == '=' else sorted(glob.glob(f'{F}/{src}_*.png'))[-1]
    p = Image.open(f).convert('RGB'); assert p.size == (1920, 1080), f; p.save(f'{D}/{n:02d}_{name}.jpg', quality=93, subsampling=0, optimize=True); print(n, f)
P
