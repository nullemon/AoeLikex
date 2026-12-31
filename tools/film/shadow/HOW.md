# The shadow theatre: opening and word cards of the gameplay trailer

**Share the pictures out like this** (any range by itself, the same picture on every machine; an empty work folder, else old pictures are kept; about 30 s a picture on 4 cores):

    FARM=~/farm-new bash tools/film/farm.sh theatre opening 130 200       # 0 to 390; from 354 on see-through
    FARM=~/farm-new bash tools/film/farm.sh theatre card1 0 44            # card1 to card4
    FARM=~/farm-new bash tools/film/farm.sh theatre end 0 239

With a graphics card: `CARD=OPTIX FIG=tools/film/shadow/leather python tools/film/shadow/opening.py 130 390 1920 28 <pictures>` (cards: `... 0 44 1920 28 <pictures>/card1 1 card1`, the end: `... 0 239 1920 28 <pictures>/end 1 end`).

Leather puppets as in India's old lamp theatre, cut from the game's own figures. Everything is Blender and calculation, no foreign picture.

**Drawing it** (the finished leather lies in `leather/`, nothing else is needed but Blender's Python and numpy):

    FIG=tools/film/shadow/leather python tools/film/shadow/opening.py 0 390 1920 64 <pictures>        # 13 s, 30 pictures a second; CARD=OPTIX or CUDA draws on the graphics card
    python tools/film/shadow/join.py <pictures> opening.mp4 shot1.mp4 score.wav                       # light, dark corners, the game behind the torn cloth

A picture that exists is left out, so it can be stopped and started again. Pictures 354 to 390 are see-through where the cloth is torn.
The four word cards, 45 pictures each: `opening.py 0 44 1920 64 <pictures>/card1 1 card1` (to card4). Numbers counted in the game on 31 December (`count.mjs`): 69 battles, 16 legends.
The end, 240 pictures: `opening.py 0 239 1920 64 <pictures>/end 1 end`: the name, the army marches past below it, the lamp goes out.
The whole trailer in one command: `tools/film/gameplay2/cut.py`.
Music: `tools/film/drum/gameplay_score.py out.wav` (63 s, the cloth tears at 11.8 s).

**The puppets** have true joints: every leg from two to four pieces of its own, arms, head, neck, tail, trunk in four pieces. `walk.py` plays their ways (gallop, trot, walk, shot, thrust);
`stage.py` lays a puppet together to one picture (`figure`), `opening.py` leads them: `goes(...)` works the step out from the place, so a foot on the ground stays where it is. Never set step and place apart.
Check a gait with a strip, 24 pictures of one round with a mark under every standing foot: `python walk.py leather horse_red,elephant_red,spear_red strip.jpg` (or `... trot`).

**Making the leather anew** (needs bpy, OpenEXR, scipy, shapely):

    python pieces.py F horse red blue ; pieces.py F elephant red ; pieces.py F spear red blue ; pieces.py F archer red      # every limb whole, cut from the 3D figure of the game, with the way of each joint
    python pack.py F leather horse elephant spear archer                                                                  # smaller, as webp
    python props.py F                                                                                                     # trees, reeds, fort, name, cards

A picture takes 26 to 30 seconds at 1920 wide with 28 samples on four processor cores.
