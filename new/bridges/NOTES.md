# The bridges of wood and of stone (24 pictures)

`entries.json`: the entries for `bridges` in `assets/sprites/manifest.json`, names, layers and anchors as in `docs/buildings/bridge.md`. `look.jpg`: both kinds in both ways, joined from the pieces as `js/bridgeview.js` does it, with men, a horseman and a war elephant lifted by 28 and 16 (the water is only painted for this picture). Tools: `tools/blender/bridge.py`, `bridgelook.py`.

- The whole bridge is rendered at once and each pixel goes to the piece whose stone it shows. Tested: three middles in a row have no doubled pixel. Checked by eye: no seam and no gap.
- Railings 22 (stone) and 18 (wood) high, their posts at a quarter and three quarters of each piece, none on the line where the game cuts. The stone bridge hangs 40 below the plot. The caps of the end pillars are 2 pixels higher than the railing.
- The outer tile of each end stands on the bank, the inner one goes down into the water, because one tile of the ramp at least lies on land.
- No shadow on the water: a layer over the boats cannot hold one.
- Not tried in the game itself, and not with a boat under the arch.

**Known**: posts with planks laid over them, and bamboo (Arthashastra, book 10); broad piers, pointed arches and a plain parapet (Shahi Bridge at Jaunpur, 1568-69), without its pavilions. **Ours**: the number of planks and struts, the railing of canes bound with rope, the noses of the piers, the plain round stone above each pier, all measures and colours.
