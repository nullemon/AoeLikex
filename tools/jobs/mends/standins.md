# Named people played by an ordinary soldier's picture

Looked up in `js/data.js`, `js/missions/` and `assets/sprites/manifest.json` of c700f75 (Version 73). `art` alone says little: nearly every leader has one, only to borrow a walking pace. A real stand-in is a named person **without a sheet in the manifest**, or one whom a battle makes out of a common rider by giving him another name.

The order is the order of work: first who stands on the field longest.

## A. Drawn long ago, never put together: now packed

All eight directions of these seven lay finished on the branches `claude/render-a` to `claude/render-f`, no branch with all of them. Nothing was drawn again. Their dress: `tools/blender/mewar.py`, `maratha.py`.

| Unit | Who | Where | Played until now by |
|---|---|---|---|
| `sanga` | Maharana Sanga | all five battles of his campaign, the player's own leader | Rajput Horseman |
| `sangascars` | the same after Khatoli: one arm lost, one leg lame | the battles after Khatoli | as above |
| `mahmudkhalji` | Sultan Mahmud Khalji of Malwa | Gagron | Armoured Savar |
| `hasankhan` | Raja Hasan Khan of Mewat | Bayana, Khanwa | Armoured Savar |
| `ajja` | Raj Rana Ajja of the Jhalas | Khanwa, second half | Rajput Horseman |
| `ibrahimlodi` | Sultan Ibrahim Lodi | Khatoli | Ghurid Lancer |
| `rustamzaman` | Rustam Zaman of Bijapur | Kolhapur | Armoured Savar |

## B. New figures

Finished: `husainmirza`, `chhatrasal`, `shahbazkhan`, `jalaluddin`, `ikhtiyar` (entries: `standins_new.json`, look sheet: `render-out/standins/new.png`, code: `standins.patch`). Not drawn to the end: `azizkoka`, `dewaircommander`, `ramya`, `shadikhan`; dress and portraits are ready, one takes about 15 minutes: `python3 tools/blender/heroes.py <out> <unit>:<direction 0 to 7>`, then `sheet:<unit>`. Until then they show the Afghan rider with their own portrait.

Dress and what is known: `tools/blender/standins.py`.

| Unit | Who | Where | Until now |
|---|---|---|---|
| `husainmirza` | Muhammad Husain Mirza | Ahmedabad 1573, the whole battle, under the umbrella | a common Afghan rider with another name |
| `chhatrasal` | Maharaja Chhatrasal | Jaitpur, once he is free | Royal Guard |
| `shahbazkhan` | Shahbaz Khan | Kumbhalgarh 1577 to 1578 | only named in the messages, **not on the field** |
| `ikhtiyar` | Ikhtiyar-ul-Mulk | Ahmedabad 1573, last part | a common Afghan rider with another name |
| `azizkoka` | Mirza Aziz Koka | Ahmedabad 1573, from the opening of the gate | a common imperial horseman with another name |
| `jalaluddin` | Sultan Jalaluddin Khalji | Ranthambore 1291 | only named in the messages, **not on the field** |
| `dewaircommander` | Commander of the Post | Dewair 1582, the last post | **not on the field**, not named |
| `ramya`, `shadikhan` | Ramya and Shadi Khan Kakar | Panipat 1556, the two wings of Samrat Hemu | common Afghan riders with other names |

**Dewair has no "Sultan Khan" here, on purpose.** The same name and the same spear thrust are told of the battle at Dewair in 1606, and that is where the better books have him. The end page of our battle says already that one story has borrowed from the other. So the man at the last post is called Commander of the Post.

## C. Left as they are

| Who | Why |
|---|---|
| `shivajiraider` (The Last Ride) | uses the sheet of `shivajirides`: the same person on the same horse. Right as it is |
| `maharajlitter`, `kashidlitter` (Panhala) | nobody is seen: a closed palanquin |
| King of the Spring, of the Bamboo, of the Elephants, of the Southern Wood | four kings share the sheet `forestking`. It is a leader's sheet, but all four look alike |
| King Kubera of Devarashtra, King Dhananjaya of Kusthalapura (Kanchi) | they come late and for a short while, and share the sheet `forestking` too |
| "A prince of the Lodis" (Khatoli) | nobody known by name; a common Afghan rider |
| Gurdan Saini, Raja Bhagwant Das, Kirat Singh, Raja Jai Singh | only spoken of |

Common soldiers who borrow another soldier's sheet (`mughalhorse`, `bijapurhorse`, `delhihorse`, `mewarhorse`, `bhil` and others) are not named people and stand outside this list.

## Also finished and never packed

`rajaraja` and `cholasailor` lie complete on the render branches too. Their campaign is not open yet, so they are only noted here.
