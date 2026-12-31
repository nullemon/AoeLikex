Lantern light indoors in the rain (no flame). Base: main at Version 76. Goes in only after the owner's yes.

    git apply render-out/lanterns/lanterns.patch                  # js/hearth.js, 3 lines in js/render.js, tools/blender/hearth.py
    python3 tools/blender/hearth.py --list render-out/lanterns    # sheets into assets/sprites, entries into the manifest ("hearths")
    python3 tools/stamp.py

One more building (about 30-60 s), from the repository root:

    python3 tools/blender/hearth.py render-out/lanterns <name> [hut] [power=1.1 windows=1.0 pool=1.0 door=x,y,z,face]

<name> is the building's name in the manifest. The script finds doorways and windows by their dark material ('#1d120b'); it prints how many
it found. hut: faint doorway glow only. Then look at it in the game in the rain. The list in the game is the manifest group "hearths".
