# First pictures by "City houses" (29 December 2026)

Each `new/<name>/look.jpg`: top row the new thing between three old ones, three times enlarged; middle row more views; bottom row at the true pixels of the sheets. The names below are the ones in docs/next-work-8-laptop.md.
Only chosen pictures are drawn, on the processor. No sheets, no states, no button pictures yet: they wait for the yes in docs/answers-new.md. Nothing in `assets/` is touched.

**javelin**, `tools/blender/newfolk.py`. Known by: four javelins spread over his shoulder, bare chest, headband with a feather, small round cane shield, arm thrown far back. Shown: standing, walking, two moments of the throw.
Known: foot soldiers with javelins in place of bows (Arrian, Indica 16: https://en.wikipedia.org/wiki/Indica_(Arrian)). Ours: the cane shield, for which I found no early source, the basket on his back, the clothes.

**vaidya**, same file. Known by: white coat to the knee with a leaf green border, big bag with green herbs, bowl in his hand, grey beard. Shown: standing, walking, kneeling to give medicine. No weapon, no staff, no beads, no sign: a doctor.
Known: medical care and planted healing herbs in Ashoka's second rock edict (https://en.wikipedia.org/wiki/Major_Rock_Edict). Ours: all he wears. Faxian's report of the hospitals is not checked yet.

**ram**, `tools/blender/newcarts.py`. Known by: a bowed roof of thick planks under rows of bamboo mats smeared with wet clay, a trunk with an iron head swinging on ropes, four men, no animals and no skins. The machine is a tenth smaller than in the first picture, the men are as tall as all others. Shown: standing, pushed, trunk drawn back, the blow.
Known only in general: rams were used at sieges in India (https://en.wikipedia.org/wiki/Siege_engine tells of rams and of elephants used as such). I found no picture or description of a covered Indian one: the form is ours.

**caravan**, same file. Known by: hood of cane matting, bales, rolls of cloth, jars. Shown: standing, walking, the cart left on its prop, the two oxen running off unhitched. The oxen are those of our other carts.
Known: goods brought overland from Paithan and Ter to Bharuch (Periplus: https://depts.washington.edu/silkroad/texts/periplus/periplus.html; its words on the wagons are still to be read there). Ours: the form of the cart.



## Finished sheets
Each folder `new/<name>/` holds the sheet, `<name>.json` (`entry` goes into manifest.json under `units`; `pace` and `crop` are the numbers for PACE and CROPS in js/sprites.js), `button.png` (the button picture, cut as `icon()` cuts it, in red) and `table.jpg` (all to look at).

**caravan**: `idle` 1, `walk` 8, `left` 1 (the cart alone on its prop), as the supply cart has them. No picture of the oxen running off: the game's own are used.

**vaidya**: `idle` 8, `walk` 8, `attack` 8 (he kneels and gives medicine: play it when he heals), `hurt` 2, `die` 8, `rot` 5, as the villager has them.

**javelin**: `idle` 8, `walk` 8, `attack` 8, `attack2` 8, `guard` 4, `hurt` 2, `die` 8, `rot` 5, as the spearman has them. The javelin leaves his hand with the fourth picture of `attack` and `attack2`; the hand is empty for three pictures, then he draws the next from his back. The flying javelin itself is the game's to draw. His button is cut from direction 1, because in direction 0 the shaft crosses his face.

**The owner's word on the caravan (29 December 2026): when the cart is attacked or taken, the oxen are never damaged; they are freed from the cart and run away.** In the game: at the first blow, or when robbers reach it, send the event `unhitch` (as js/missions/akbar.js does; js/life.js lets two unharmed oxen run off) and set `u.left`, so that the picture `left` shows the cart alone on its prop. No picture of a hurt or fallen ox exists in the sheet, and none is to be made.
