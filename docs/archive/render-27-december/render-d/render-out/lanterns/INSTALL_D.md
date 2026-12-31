Render helper D. Base: main at Version 76, after render helper E's lanterns.patch. All goes in only after the owner's yes.

    git apply render-out/lanterns/pots.patch                       # js/pots.js, 3 lines in js/render.js: fire pots in the Royal Hall
    cp render-out/lanterns/pots.py tools/blender/
    python3 tools/blender/pots.py --list render-out/lanterns       # the pot sheet into assets/sprites and the manifest ("pots")
    python3 tools/blender/hearth.py --list render-out/lanterns     # with E's script: the lantern light sheets
    git apply render-out/lanterns/rain.patch                       # rain lasts about 11-14 minutes, one in four or five 20-30 (the owner)
    python3 tools/stamp.py

Lantern light (hearth_*): ages 3 and 4: house, house2, house3, storehouse, market, mill, vidya, elephantpen, town (court hall, rendered from sabha), town2 (old hall), and wonder_a4 (garden palace).
Not done: siegeyard (not in rise.THINGS), wonder_a2/a3 (stupa, temple).
Fire pots: age 3 hall only (five pavilions). Ages 1-2 have no pavilions; age 4's are closed by arches and hide the flame.
