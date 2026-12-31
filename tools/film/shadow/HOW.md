# The shadow theatre: opening and word cards of the gameplay trailer

Leather puppets as in India's old lamp theatre, cut from the game's own figures. Everything is Blender and calculation, no foreign picture.

**Drawing it** (the finished leather lies in `leather/`, nothing else is needed but Blender's Python and numpy):

    FIG=tools/film/shadow/leather python tools/film/shadow/opening.py 0 390 1920 64 <pictures>        # 13 s, 30 pictures a second; CARD=OPTIX or CUDA draws on the graphics card
    python tools/film/shadow/join.py <pictures> opening.mp4 shot1.mp4 score.wav                       # light, dark corners, the game behind the torn cloth

A picture that exists is left out, so it can be stopped and started again. Pictures 354 to 390 are see-through where the cloth is torn.
The four word cards, 45 pictures each: `opening.py 0 44 1920 64 <pictures>/card1 1 card1` (to card4). Numbers counted in the game on 31 December (`count.mjs`): 69 battles, 16 legends.
The end, 240 pictures: `opening.py 0 239 1920 64 <pictures>/end 1 end`: the name, the army marches past below it, the lamp goes out.
The whole trailer in one command: `tools/film/gameplay2/cut.py`.
Music: `tools/film/drum/gameplay_score.py out.wav` (63 s, the cloth tears at 11.8 s).

**Making the leather anew:** `figures.py` (a unit from the side) > `leather.py` (dyes, lines, holes) > `joints.py` (loose legs, rivets); `props.py` (tree, fort, name, cards). Then saved as webp.

    W=3200 H=3000 python figures.py F warelephant walk:00/24 840 ; leather.py F/warelephant_walk_00.npz F/elephant_red.png red 1.8
    W=2600 H=2000 python figures.py F horseman attack:3 840      ; leather.py F/horseman_attack_3.npz F/horse_red.png red 1.5
    W=2100 H=2700 python figures.py F spearman guard:0 1260      ; leather.py F/spearman_guard_0.npz F/spear_red.png red 1.7
