Village figures and their code, on claude/wizardly-curie-rkbddg 29ea290 (Version 75):

    git apply render-out/village/village_folk.patch
    cp render-out/village/{hunter,mastersmith,trader}.png assets/sprites/
    python3 tools/stamp.py

Overgrown fallen hall (no code change):

    git apply render-out/hallwild/hallwild.patch
    cp render-out/hallwild/sabha{,_a2,_a3,_a4}_wild.png assets/sprites/
    python3 tools/stamp.py
