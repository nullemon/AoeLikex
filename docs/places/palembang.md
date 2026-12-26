# Palembang on the Musi, 1025

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/palembang.json`. Used by `srivijaya` (js/missions/rajendra_sea.js). Sketch plan with north, scale and tile numbers: [palembang.jpg](palembang.jpg) (left: the measured ground; right: the land of the game).

The land is turned so that the river Musi runs along the bottom of the screen: north points up and to the right (30 degrees). It is 9.5 by 11 km; one tile is about 86 m. The ground is flat and only a few metres above the river, as it is in truth.

## Why here
Wikipedia's page on the Chola invasion of Srivijaya names Palembang as the first place attacked, and the Kadatuan, the king's palace, as plundered. Old Palembang lay on the north bank of the Musi. The palace is put at Karanganyar in the west of today's city, where the remains of old canals and ponds are shown as the park of the Srivijaya kingdom; the monasteries are put on Bukit Seguntang beside it, the highest ground of the city, where Buddhist remains were found. **Both spots are from memory, not from a page we read**, and that the palace stood at Karanganyar is one opinion among several.

## Sources
- [Chola invasion of Srivijaya](https://en.wikipedia.org/wiki/Chola_invasion_of_Srivijaya): read. The fleet down the west coast of Sumatra, Barus, the Sunda Strait, Palembang, the Kadatuan, King Sangrama Vijayottunggavarman taken, the "Vidhyadara Torana", the jewelled war gate; 1025.
- [Srivijaya](https://en.wikipedia.org/wiki/Srivijaya) and [Rajendra I](https://en.wikipedia.org/wiki/Rajendra_I): read in part.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| The palace (Karanganyar) | -3.0019, 104.7353 | 33, 91 | from memory; one opinion among several |
| The monasteries (Bukit Seguntang) | -2.9989, 104.7264 | 21, 91 | from memory; the hill is real; the mark is on its southern slope (measured 12 to 13 m), the top, 29 to 30 m, is a little north of it |
| The harbour | -2.9799, 104.7653 | 66, 56 | guessed: the middle of the old river front |
| The landing of the Chola ships | about -2.983, 104.791 | 93, 43 | invented: on the bank below the town |
| The two watch fires | | 76, 50 and 47, 47 | invented |

## Real
The course of the Musi through the city, the flat ground on both sides, the low rise of Bukit Seguntang.

## Squeezed and smoothed
The Musi is drawn by hand along the measured low ground as one arm, four tiles wide (in truth it is about 400 m here, so this is close). Its side rivers and canals, of which old Palembang was full, are left out: the game's water cannot yet show them. The south bank is closed, nothing happens there. A city and a fleet are a few houses, five ships and about 60 men on each side.

## Guessed
Where the ships landed, which way the Cholas went, where watch fires stood, that the town came with torches for the ships.

## Free
**No ship sails in this battle**, because boats that move on water are not yet in the game. The Chola ships lie with their bows on the bank, empty. So the voyage of the story (the open sea, Barus, the southern strait) is not played, and the first goal, "Reach Palembang unseen", is played on land: round the harbour through the dark fields. Four messages of the writing file that belong to the voyage are therefore not shown. Invented for the play: the palace that has only half its guard when nobody has warned it; the gate that is taken down by soldiers' hands and moves on rollers only while soldiers walk beside it; the boat that rows north for the fleet at the first alarm, and the marines who land when the sails are seen. King Sangrama is taken when his guard is beaten; he cannot be killed. Nobody is plundered in the game except the king's gate. A soldier who stands on the ground of the monasteries for more than a few seconds loses the battle.

## Left out
Every holy place except the one monastery that stands for all and cannot be touched. The other places of the inscription (Pannai, Malaiyur, Kadaram and the rest). The plundering of the city.

## Pictures that are needed
Stand-ins are used and marked in `js/data.js`:
- **Chola Ship on the Bank** (`cholaship`, 2 by 2 tiles; now the covered trench): a sea-going sewn-plank ship with its bow on a muddy river bank, sail furled, nobody in it; two damaged states and a burnt wreck.
- **Jewelled War Gate** (`wargate`, 4 by 1 tiles; now the city gate): a free-standing ceremonial gateway (torana) of carved wood or stone, set with jewels, in the style of Srivijaya; no wall beside it.
- **The War Gate on Rollers** (`wargateload`; now the supply cart): the same gate lying in pieces on a sledge of logs.
- **Monastery** (`vihara`, 6 by 6 tiles; now the Great Stupa): a Buddhist monastery of brick with a stupa, Sumatran style.
- **King Sangrama Vijayottunggavarman** (`sangrama`; now the guardsman): on foot, a Malay king in a jewelled headdress and silk waist cloth, with a kris or sword. He gives up his sword; no picture of his death is needed.
- **Commander of the Fleet** (`fleetcommander`; now the Chola guardsman): a Chola sea officer on foot, no name is recorded. He is in the battle because no source says that the emperor sailed himself.
- **Soldiers of Srivijaya**: now the common spearmen, swordsmen, archers and guardsmen under the Srivijaya flag.
- Houses of the town on posts over the water (now the common houses).

## Unsure (added after the second reading)
- **Where King Sangrama was captured.** The Thanjavur inscription calls him king of Kadaram (Kedah) and names no city for the capture. Wikipedia's page on the king puts it at Kadaram, its page on the invasion at Palembang. The game puts the war gate at Palembang; that is our choice, and the truth text says that the inscription names no city.
- **Whether Palembang was the capital.** It is the usual view; some say Muaro Jambi.
- **How long the Cholas held anything.** The game's truth says "nothing for long"; Wikipedia also has the other view, Chola power in the north of the strait for decades.
- **Why the war was made.** No attack on the Cholas is known, but Srivijaya may have hindered Chola trade; the story therefore says "as far as we know".
