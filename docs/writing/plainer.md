# Plainer texts for the game

For whoever may change `js/`. Nothing here is in the game yet.

## 1. The battles
205 texts of the battles that are in the game: goals, hints, messages, victory and defeat. 113 of them were longer than 110 letters. `story` and `truth` are left out, because they are spoken.

- "Old" is copied exactly from the file, so it can be searched for. Where only part of a sentence is shown, only that part changes. Keep every `${...}` as it stands.
- Lengths were counted with three letters for a number and fourteen for a name. A very long name can go a little over 110.
- **One word for one thing:** a carried chair is a *palanquin*; a tunnel is a *tunnel*, not a gallery; "ask for terms" is *ask for peace*; "their guard is spent" is *beaten*.
- **The spoken story of Panhala** (`shivaji_rain.js`, line 21) still says "litter". Change it only when that story is recorded anew. `docs/writing/shivaji.json` says palanquin everywhere now.
- **A mistake in Mahoba** (`prithviraj_early.js`, line 189): the hint asks for half of your men, but `T.need` is a third. The new hint says a third.

### ashoka.js

- line 32 (too long)
  - old: Cross the river, break a gate of the city and bring down the Royal Hall. The gates to the north and east are less watched.
  - new: Cross the river, break a gate and bring down the Royal Hall. The north and east gates have fewer guards.
- line 67 (too long)
  - old: Kalinga lies across the river, to the north: here that is the upper right. Its rampart has two gates in every side, and those towards you are watched.
  - new: Kalinga lies across the river, at the upper right. Every side has two gates, and those near you are guarded.
- line 69
  - old: There are no more lines here, only streets and people.
  - new: There are no rows of soldiers here, only streets and people.
- line 121 (too long)
  - old: The hall is burning and the streets are quiet. In your fight ${g.stats[0].lost + g.stats[1].lost} lie dead. The man who won the real one had his regret carved into rock, where it can still be read.
  - new: The hall burns. ${g.stats[0].lost + g.stats[1].lost} men have died. The real Ashoka was sorry, and had it carved into rock.
- line 122
  - old: The white umbrella goes down, and with it the war.
  - new: Your men no longer see the king’s white umbrella, and they stop fighting.

### hammir.js

- line 65 (too long)
  - old: Their machines set out one after the other. In the valley they are quick, on the steep path they creep. Meet them there.
  - new: Their machines come one by one, fast in the valley and slowly on the steep path. Meet them on the path.
- line 137 (too long)
  - old: Three fires burn on the path, and the camp below is being packed. The old Sultan will not pay for your rock with more lives.
  - new: Three fires burn on the path. The old Sultan packs his camp. Your rock would cost him too many men.
- line 187
  - old: Now they run in earnest. Their horses are tired, and their camp is badly guarded.
  - new: This time they are really running. Their horses are tired, and few men guard their camp.
- line 241
  - old: Ulugh Khan rides back to Delhi without his baggage. Your guests have paid for their supper.
  - new: Ulugh Khan rides back to Delhi and leaves his tents behind. Your guests have fought well for you.
- line 276
  - old: ride out while his camp mourns.
  - new: ride out while his men mourn him.
- line 307 (too long)
  - old: Choose a stone thrower and show it a place: there the stone will fall. The one in the west also reaches the mound.
  - new: Choose a stone thrower, then tap where the stone should fall. The western one also reaches the mound.
- line 404 (too long)
  - old: Destroy the ramp whenever it nears the wall, save your grain, and do not give your best men to generals you doubt.
  - new: Destroy the ramp when it nears the wall, save grain, and do not give your best men to generals you doubt.
- line 434 (too long)
  - old: The ramp grows towards the western tower. When it is near the wall, some men there can set it on fire. Your stone throwers can slow it down.
  - new: The ramp grows towards the western tower. Slow it with stones. When it is near, send men there to burn it.
- line 514 (too long)
  - old: The great rains have come, and the ramp slides back into the gorge. Your guests are safe, and the gate is still yours.
  - new: The great rains wash the ramp into the gorge. Your guests are safe, and the gate is still yours.

### naiki.js

- line 39 (too long)
  - old: Ride past the lords of Nadol and Jalor so that they see the child. Keep the enemy from the river. When his whole army is through the narrow way, let the lord of Abu close it. Then thirst fights for you.
  - new: Show the child to both lords. Keep the enemy from the river, and close the narrow way when all are through.
- line 59
  - old: ${l.name} has waited for the king. Now he fights because he must.
  - new: ${l.name} never saw the king. The enemy is here, so he fights all the same.
- line 73
  - old: They are parched. Some of them can hardly keep in the saddle. Now, forward!
  - new: They are so thirsty that some can hardly stay on their horses. Now, forward!
- line 73
  - old: Thirst begins to tell. Their horses hang their heads.
  - new: Thirst makes them weak. Their horses hang their heads.
- line 87
  - old: Muhammad of Ghor is hard pressed, and his guard brings him out of the fight. They are still too strong.
  - new: His guard leads Muhammad of Ghor out of the fight. Beat more of his men first.
- line 107 (too long)
  - old: A drum on the mountain. Dharavarsha of Abu comes out of the woods and closes the narrow way. Nobody brings them water now.
  - new: A drum on the mountain! Dharavarsha closes the narrow way. Now nobody can bring them water.
- line 107
  - old: Dharavarsha comes out of the woods, but not all of them are through. The rest will fall on his back.
  - new: Dharavarsha closes the way too early. Some are still outside, and they will attack him from behind.
- line 122 (too long)
  - old: Muhammad of Ghor is wounded, and his men carry him away to the north. The child on the elephant asks whether it is over.
  - new: Muhammad of Ghor is wounded, and his men carry him north. “Is it over?” asks the child on the elephant.

### porus.js

- line 25 (too long)
  - old: Craterus is crossing before your camp with everything they held back, and Ambhi of Taxila with him. This is their last throw.
  - new: Craterus and Ambhi of Taxila are crossing in front of your camp. This is their last attack.
- line 24
  - old: Do not meet the pikes head on with elephants alone.
  - new: Do not send elephants alone against the front of the pikes.
- line 33 (too long)
  - old: Scouts from upstream: men and horses are moving behind the wooded headland, and there are boats by the island. How many will you send there, and how many stay at the ford?
  - new: Men, horses and boats have been seen up the river. How many will you send there, and how many stay here?
- line 42 (too long)
  - old: Hold the camp and keep Porus alive. Leave some elephants near the ford before your camp: Craterus is waiting for you to take them away.
  - new: Hold the camp and leave some elephants at the ford. Craterus crosses as soon as they are gone.
- line 126
  - old: Alexander’s last crossing has failed, and he sends to ask for terms, one king to another.
  - new: Alexander’s last crossing has failed. He sends a man to ask for peace, one king to another.

### pratap.js

- line 25 (too long)
  - old: Kettle-drums! “The emperor himself is coming!” It is not true, but the broken men turn round, and the rear guard rides up.
  - new: Drums! “The emperor himself is coming!” It is not true, but their men turn round and fight again.
- line 57 (too long)
  - old: Man Singh’s army stands in several bodies on the plain. Strike one at a time. The wounded can rest in the pass behind you.
  - new: Man Singh’s army stands in several groups. Strike one at a time. The wounded can rest in the pass behind you.
- line 123
  - old: Break their front: ${T.bodies.filter((b) => b.state === 2).length} of 3 bodies
  - new: Break their front: ${T.bodies.filter((b) => b.state === 2).length} of 3 groups
- line 95
  - old: His guard is spent. Now go for Man Singh’s elephant!
  - new: His guard is beaten. Now go for Man Singh’s elephant!
- line 102 (too long)
  - old: Everybody hunts the umbrella. The Jhala chief asks for it: give it to him, and they will follow him instead of you.
  - new: The enemy follows the king’s umbrella. Give it to the Jhala chief, and they will hunt him instead of you.
- line 104 (too long)
  - old: If the day is lost, Mewar still needs you. Bring Pratap back through the pass, behind you, and he lives to fight on.
  - new: If you cannot win, bring Pratap back through the pass behind you. Mewar still needs him.
- line 118 (too long)
  - old: The Jhala chief rides off under the umbrella, and the whole army follows him. Now take Pratap back through the pass.
  - new: The Jhala chief rides off with the umbrella, and they follow him. Now take Pratap back through the pass.
- line 134
  - old: The field is Man Singh’s, but not the man he came for. ${lost} of yours stay behind. The hills close behind you.
  - new: Man Singh has the field, but not Pratap. ${lost} of your men are dead. The hills hide the others.
- line 164 (too long)
  - old: Three roads lead to the town, and your hidden path runs across all three. Wait where they meet it, and take the carts there.
  - new: Your hidden path crosses all three roads to the town. Wait at the crossings and take the carts there.
- line 190
  - old: The cart is yours. ${T.taken === 1 ? 'The driver runs, and nobody hurts the oxen. ' : ''}Your men eat well${join.length ? ', and new men join you' : ''}.
  - new: The cart is yours. ${T.taken === 1 ? 'The oxen are unharmed. ' : ''}Your men eat well${join.length ? ', and new men join you' : ''}.
- line 267 (too long)
  - old: Four columns stand on the plain. Stay among the trees until they have gone. Small patrols you may catch, far from the others and quietly.
  - new: Four armies stand on the plain. Hide until they have gone. Small patrols you may catch, if no army is near.
- line 278
  - old: A patrol is caught: ${T.caught.length} of ${RIDES.length}. Three of your men ride its horses now, and nobody at Mohi knows of it.
  - new: A patrol is caught: ${T.caught.length} of ${RIDES.length}. Three of your men ride its horses now. Mohi knows nothing.
- line 314 (too long)
  - old: By the time the news reaches the road, you are back in the hills. The emperor holds only the ground his army stands on.
  - new: When they hear of it, you are back in the hills. The emperor rules only where his army stands.
- line 315 (too long)
  - old: Too few of your men are left, or too much time has gone by. A new army is on the road, and you must go back to the hills.
  - new: You have too few men left, or you took too long. A new army is coming. Back to the hills!
- line 346
  - old: The first post is asleep. Its beacon stands beside it: put riders there, and nobody can light it.
  - new: The first post is asleep. Put riders beside its beacon, the alarm fire, and nobody can light it.
- line 373 (too long)
  - old: Post ${k + 1} is yours${fire.lit ? '' : ', and no fire was lit'}. Your men rest, and three riders of the valley join you. On to the next!
  - new: Post ${k + 1} is yours${fire.lit ? '' : ', and no fire was lit'}. Three riders of the valley join you. On to the next!
- line 387 (too long)
  - old: All four posts are yours, and six riders of the valley join you. But ${T.lit === 1 ? 'one fire was' : `${T.lit} fires were`} seen on the plain, and horsemen are coming. Hold the last post until evening!
  - new: All four posts are yours, but ${T.lit === 1 ? 'one fire was' : `${T.lit} fires were`} seen. Horsemen are coming. Hold the last post until evening!
- line 387 (too long)
  - old: All four posts are yours, and nobody has seen a fire. Only a small troop comes to look. Hold the last post until evening!
  - new: All four posts are yours, and nobody saw a fire. Few enemies come. Hold the last post until evening!
- line 408
  - old: The garrisons further on hear of it, and pack.
  - new: The soldiers in the other forts hear of it, and pack.
- line 316
  - old: His horse brings him out of the fight, but the plain gives no cover, and the attack is over.
  - new: His horse carries him out of the fight. The attack is over.

### pratap_sieges.js

- line 70 (too long)
  - old: Their guns are too far off to reach by day. When a piece of wall falls, stand in the gap. Your masons mend it at night.
  - new: By day you cannot reach their guns. When a piece of wall falls, stand in the gap. At night it is mended.
- line 77
  - old: Smoke at the head of the ${def.name} trench: a mine! Get your men away from the wall there!
  - new: Smoke at the end of the ${def.name} trench: gunpowder! Get your men away from the wall there!
- line 78
  - old: The mine has torn the wall open. Into the gap!
  - new: The gunpowder has torn the wall open. Into the gap!
- line 84 (too long)
  - old: Night falls, and the guns are silent. The masons go to the gaps with torches. Guard them, but keep your captains out of the light!
  - new: Night falls. The masons go to the gaps with torches. Guard them, but keep your captains in the dark!
- line 86
  - old: Morning. ${NIGHTS - n} more ${NIGHTS - n > 1 ? 'nights' : 'night'} to hold. Four men of the fort have taken up arms.
  - new: Morning. ${NIGHTS - n} more ${NIGHTS - n > 1 ? 'nights' : 'night'} to hold. Four more men of the fort will fight.
- line 96
  - old: A storming party gathers at the ${TRENCHES[k].name} trench.
  - new: Men are gathering at the ${TRENCHES[k].name} trench. They will attack the wall.
- line 140 (too long)
  - old: Five nights, and every morning the wall stood again. The great camp on the plain has eaten the country bare, and it begins to pack.
  - new: Five nights, and every morning the wall stood again. The great camp has no more food, and it begins to pack.
- line 191 (too long)
  - old: Keep men on the eastern and southern walls. As long as Shahbaz Khan believes that you will fight here, he calls his watchers out of the forest.
  - new: Show men on the east and south walls. If Shahbaz Khan thinks you will fight, his guards leave the forest.
- line 214
  - old: One of the four pickets has gone.
  - new: One of the four guard posts has gone.
- line 214
  - old: One picket is left on each path. With luck and good men you could break through.
  - new: One guard post is left on each path. With luck and good men you could break through.
- line 215
  - old: Morning. Shahbaz Khan calls a picket out of the forest, to storm the wall with him.
  - new: Morning. Shahbaz Khan calls guards out of the forest to attack the wall.
- line 216
  - old: Morning. He does not trust the quiet: his pickets stay in the forest.
  - new: Morning. He thinks that you may leave: his guards stay in the forest.
- line 255
  - old: Pickets in the forest: ${left} of 4
  - new: Guard posts in the forest: ${left} of 4
- line 254
  - old: ${T.faith < 0.3 ? 'They doubt that you will stay' : 'They believe that you will stay'}: ${T.men || 0} men on the wall, ${EYES[g.difficulty] || 9} needed
  - new: ${T.faith < 0.3 ? 'They think you will leave' : 'They think you will stay'}: ${T.men || 0} men on the wall, ${EYES[g.difficulty] || 9} needed
- line 263
  - old: The garrison is spent, and nobody is left to go with Pratap into the hills.
  - new: Too few men are left to go with Pratap into the hills.
- line 296 (too long)
  - old: Your people gather food at the camp. Tap the camp to raise Bhil archers and riders. When its smoke is seen, a column comes: be gone by then.
  - new: Gather food. Tap the camp to train Bhil archers and riders. When the enemy sees its smoke, move away.
- line 316 (too long)
  - old: They have seen your smoke! A column is on its way to the camp, and as long as they see it, they will not grow tired.
  - new: They have seen your smoke! Soldiers are coming to the camp. Move, or they will never give up.
- line 339 (too long)
  - old: Jagannath goes home without you, and half of each garrison goes with him! Bhamashah brings twelve men. Now take back Udaipur and Gogunda.
  - new: Jagannath goes home! Bhamashah brings you twelve men. Now take back Udaipur and Gogunda.
- line 361
  - old: is yours again.${men.length ? ' The last of the garrison lay down their arms and go home.' : ''}
  - new: is yours again.${men.length ? ' Its last soldiers put down their weapons and go home.' : ''}
- line 377
  - old: The tents are struck. The families go to
  - new: The tents are packed. The families go to
- line 396 (too long)
  - old: The families have lost too many camps. They scatter into the villages, and without them you cannot stay in the forest.
  - new: The families have lost too many camps and leave the forest. Without them you cannot stay there.

### prithviraj.js

- line 37 (too long)
  - old: There they are, beyond the dry stream bed. Hold your ground with spears and elephants. When their lancers charge, send your wings round them.
  - new: There they are! Stay here with spears and elephants. When their riders charge, attack them from the sides.
- line 47
  - old: You have left your ground, and your clans are not here yet! Both their wings close in at once.
  - new: You went forward too early! The other clans are not here yet, and the enemy comes from both sides.
- line 65
  - old: His guard is spent. Now go for Muizz ad-Din!
  - new: His guard is beaten. Now go for Muizz ad-Din!
- line 93 (too long)
  - old: Muizz ad-Din is wounded in the arm! A young soldier leads his horse out of the fight. The Ghurids are breaking!
  - new: Muizz ad-Din is wounded in the arm! A young soldier leads him away. The Ghurids are running!
- line 117
  - old: The Ghurids ride for the hills. ${g.stats[0].lost} of your men and ${g.stats[1].lost} of theirs stay behind on the plain.
  - new: The Ghurids ride for the hills. ${g.stats[0].lost} of your men and ${g.stats[1].lost} of theirs are dead.

### prithviraj_early.js

- line 59 (too long)
  - old: Three commanders, three camps. Each obeys only inside the circle of flowers round Prithviraj. Fight beside a commander, and he will learn to trust you. The wounded recover at the tents.
  - new: A commander obeys only inside Prithviraj’s ring of flowers. Fight beside him, and he will trust you.
- line 75 (too long)
  - old: ${c.name} raises his hand to you, and sends for the men he had kept back. From now on he follows wherever you send him.
  - new: ${c.name} trusts you now and brings more men. From now on he goes wherever you send him.
- line 136
  - old: Another band of hired riders! Word of the pay is going round.
  - new: Another band of hired riders! They have heard that Nagarjuna pays well.
- line 142
  - old: Devabhata gathers the garrison before the hall.
  - new: Devabhata gathers his soldiers in front of the hall.
- line 147 (too long)
  - old: Devabhata lays down his sword, and the garrison does the same. Gudapura is yours. Nobody touches the families in the hall.
  - new: Devabhata and his men lay down their swords. Gudapura is yours. Nobody harms the families in the hall.
- line 165 (too long)
  - old: ${names(n)} ${n.length > 1 ? 'ride' : 'rides'} home beside you, and not in front of you any more. Of the cousin there is only dust on the northern road.
  - new: ${names(n)} ${n.length > 1 ? 'trust' : 'trusts'} you now. Your cousin has fled to the north.
- line 189 (too long)
  - old: Rest at the lake Kirat Sagar, beat Alha and Udal before Mahoba, then bring half your men home to the west. A village that you have robbed closes its road.
  - new: Drink at Kirat Sagar, beat Alha and Udal, and bring a third of your men home. Robbed villages close the road.
- line 222 (too long)
  - old: This is ${v.name}. Buy its grain, take it, or ride on: choose under the tasks. A robbed village will close this road behind you.
  - new: This is ${v.name}. Buy its grain, take it, or ride on. A robbed village will close this road later.
- line 225 (too long)
  - old: ${v.name} has not forgotten that you paid. There is water for your men, and the riders behind you are sent down the wrong path.
  - new: ${v.name} remembers that you paid. You get water, and the riders behind you are sent the wrong way.
- line 236 (too long)
  - old: Now to the water! Lead Prithviraj to Kirat Sagar and hold the shore, so that your men can drink. Alha is still gathering his army.
  - new: Now lead Prithviraj to Kirat Sagar and hold the shore, so that your men can drink. Alha is not ready yet.
- line 241 (too long)
  - old: Your second column has caught up: Bhuvanaikamalla with the elephants and the slow foot. They are on their way to the lake.
  - new: Bhuvanaikamalla is here with the elephants and more foot soldiers. They are going to the lake.
- line 254 (too long)
  - old: Alha’s foot gives way. He is forming the second line. Bind the wounds, and draw your men together at the water!
  - new: Alha’s foot soldiers fall back. More will come. Gather your men at the water and let them rest!
- line 266 (too long)
  - old: The field is yours! Paramardi shuts his gates and sends out silver, so that you go. The sun is low. Now home to the west, a third of your men at least, and you with them.
  - new: You have won! Paramardi pays you silver to leave. Now bring Prithviraj and a third of your men home.
- line 269
  - old: The people of ${names(shut)} have not forgotten. They have closed the road and lit ${shut.length > 1 ? 'the beacons' : 'the beacon'}.
  - new: You robbed ${names(shut)}. The people have closed the road and lit ${shut.length > 1 ? 'alarm fires' : 'an alarm fire'}.
- line 311 (too long)
  - old: Your men carry the sacks out of ${v.name}. They eat well. Nobody is hurt, but the people stand at the edge of the wood and look at you.
  - new: Your men take the grain of ${v.name} and eat well. Nobody is hurt, but the people will remember it.
- line 328 (too long)
  - old: ${T.safe} of your ${T.all} men came back. Paramardi knows your name now. ${robbed ? 'So do the villages, and they will not sing about you.' : 'You took nothing from the villages without paying, and that is told as well.'}
  - new: ${T.safe} of your ${T.all} men came back. ${robbed ? 'The villages will not forget that you robbed them.' : 'The villages will not forget that you paid them.'}

### prithviraj_last.js

- line 40 (too long)
  - old: Wake the camp. Do not chase the archers: a tired army is a beaten army. Close to Prithviraj, inside the ring, the shields are closed. Hold until evening, or wound Muizz ad-Din.
  - new: Wake the camp and stay close to Prithviraj. Do not chase archers. Hold until evening, or wound Muizz ad-Din.
- line 69 (too long)
  - old: Now you can see it: the fires across the stream were burning before empty tents. He left them there for you to look at.
  - new: Now you can see it: the tents across the stream are empty. He left the fires burning to trick you.
- line 101
  - old: cannot bear the arrows any longer and ride out after them! Only Prithviraj can hold them.
  - new: have had enough of the arrows and ride out! Bring Prithviraj to them to stop them.
- line 121 (too long)
  - old: The ground shakes. Muizz ad-Din has kept his best riders back all day, on fresh horses. Spears and elephants to the front!
  - new: Muizz ad-Din sends his best riders now, on fresh horses. Spears and elephants to the front!
- line 131
  - old: His guard is spent. Now go for Muizz ad-Din!
  - new: His guard is beaten. Now go for Muizz ad-Din!
- line 133 (too long)
  - old: The sun is down, and your line still stands. Muizz ad-Din has nobody fresh left. He gives the sign to turn back.
  - new: The sun is down, and you still stand. Muizz ad-Din has no fresh men left, and he turns back.
- line 147 (too long)
  - old: Bread and water go round, and wounds are bound. Leave the men standing near the king’s tent for a moment, and their breath comes back.
  - new: Your men get bread and water. Leave them near the king’s tent for a moment, and they will be strong again.
- line 156
  - old: Your men: ${men}. Lost below ${Math.ceil(T.all * 0.15)}
  - new: Your men: ${men}. With fewer than ${Math.ceil(T.all * 0.15)} you lose
- line 162 (too long)
  - old: Evening comes, and nobody has run. ${g.stats[0].lost} of yours lie on the plain, and the riders of Ghor go back the way they came.
  - new: It is evening, and nobody has run. ${g.stats[0].lost} of your men are dead. The riders of Ghor go home.
- line 162 (too long)
  - old: A second time a lance has found him on the field of Tarain. ${g.stats[1].lost} of his riders stay behind, and ${g.stats[0].lost} of your men.
  - new: Muizz ad-Din is wounded at Tarain for the second time. ${g.stats[1].lost} of his men and ${g.stats[0].lost} of yours are dead.

### pulakeshin.js

- line 42 (too long)
  - old: Pickets at the passes see what is under the dust. Meet the real columns while they are still on the steep path. If too many cross the river, the south lies open.
  - new: Keep a few men at each pass to see who is coming. Meet the real attacks on the steep path.
- line 68
  - old: Your picket at ${p.name} sees ${listed(q.men)}.
  - new: Your men at ${p.name} see ${listed(q.men)}.
- line 146 (too long)
  - old: Archers on a hill shoot much further. Keep some men on each, and the rest in the town, where they can reach both. After dark, go down from the southern hill to his camp.
  - new: Archers shoot further from the hills. Hold both. After dark, go down from the southern hill to his camp.
- line 205
  - old: The horns wake the whole army, and Paranjothi is brought behind it.
  - new: Horns wake the whole army, and it closes round Paranjothi.
- line 235 (too long)
  - old: Paranjothi is driven from his own camp in the dark, and his army goes back to the south without him to lead it.
  - new: Paranjothi is driven from his camp in the dark. Without him his army goes back to the south.

### pulakeshin_early.js

- line 14 (too long)
  - old: Send it to a village. It unloads there and comes back for more. The driver and the oxen are never harmed; only the grain can be lost.
  - new: Send it to a village. It unloads and comes back for more. Nobody harms the oxen, but the grain can be lost.
- line 22 (too long)
  - old: Send each cart to a village with a grey sheaf. A fed village sends you men. Keep his riders away from the villages, and his army goes hungry.
  - new: Send carts to the villages with a grey sheaf. Fed villages send you men. Keep his riders away from them.
- line 83
  - old: Mangalesha breaks camp. He is coming for your store with all he has left!
  - new: Mangalesha leaves his camp. He is coming for your store with all he has left!

### samudragupta.js

- line 35 (too long)
  - old: Beat each king on his road before they join on the field. Leave some men in the city, for their riders will try the gates. Inside the walls the wounded recover.
  - new: Beat each king on his road before they join. Leave some men in the city, for riders will attack the gates.
- line 60 (too long)
  - old: They want to meet on the field in the west. Go out and take the first on his road. The watch stays in the city.
  - new: They want to meet on the field in the west. Go out and stop the first one. The guards stay in the city.
- line 82
  - old: They break up from the field and march on the city!
  - new: They leave the field and march on the city!

### shivaji.js

- line 58 (too long)
  - old: They are cooking and watering their horses. Place your bands round them, but keep out of sight of the sentries. Then fire the gun.
  - new: They are cooking. Place your bands round them, but do not let the guards see you. Then fire the gun.
- line 79
  - old: The surprise is over. Those who still stand have formed up under Fazl Khan.
  - new: The surprise is over. The rest of them stand ready under Fazl Khan.
- line 77 (too long)
  - old: Drums on the pass: the reserve from Wai has heard the gun and comes down the road. They will ride for Shivaji: take him back towards the fort, and gather your men in front of him.
  - new: More enemies come down the road from Wai! They want Shivaji. Take him back to the fort and protect him.
- line 87 (too long)
  - old: ${def.name[0].toUpperCase()}${def.name.slice(1)} ${k === 0 || k === 2 ? 'are' : 'is'} broken${q.ring ? ', pressed from two sides' : ''}. ${men.length > 1 ? 'They throw down their arms. Let them go.' : ''}
  - new: ${def.name[0].toUpperCase()}${def.name.slice(1)} ${k === 0 || k === 2 ? 'are' : 'is'} beaten${q.ring ? ' from two sides' : ''}. ${men.length > 1 ? 'They throw down their weapons. Let them go.' : ''}
- line 92 (too long)
  - old: Netaji Palkar’s riders have come up the western pass. They were told to wait for the end of the meeting, and they have waited long enough.
  - new: Netaji Palkar’s riders have come up the western pass. They are here to help you.
- line 110 (too long)
  - old: One gun from the fort! The camp jumps up, and nobody finds his weapon. You have ${T.woke - g.time | 0} seconds before they form up.
  - new: The gun! In the camp nobody finds his weapon. You have ${T.woke - g.time | 0} seconds before they are ready.
- line 119
  - old: Press each quarter from two sides: it gives up sooner
  - new: Attack each group from two sides: it gives up sooner
- line 117
  - old: Break the four quarters of the camp: 
  - new: Beat the four groups in the camp: 
- line 120
  - old: Laid down their arms and let go: ${T.spared}
  - new: Gave up and were let go: ${T.spared}
- line 129
  - old: ${T.spared} men were let go, ${won} lie in the valley, and ${lost} of your own. The elephants climb the road to the fort.
  - new: ${T.spared} men were let go. ${won} of theirs and ${lost} of yours are dead. The elephants walk up to the fort.

### shivaji_hills.js

- line 32 (too long)
  - old: They are forming up at the foot of the hill. Every heap of stones needs one man beside it. Roll it when the bend is full, not before.
  - new: They are at the foot of the hill. Put one man beside each heap of stones. Roll it when the bend is full.
- line 37 (too long)
  - old: The ${['first', 'second', 'third'][T.wave - 1]} attack is broken, and they run down the path. Bind your wounds. ${T.wave === 1 ? 'Six' : 'Eight'} men of the valley have climbed up to you.
  - new: The ${['first', 'second', 'third'][T.wave - 1]} attack is beaten. Rest your men. ${T.wave === 1 ? 'Six' : 'Eight'} men of the valley have come to help you.
- line 37 (too long)
  - old: The third attack is broken too, and they have nobody left to send. Now it is your turn: down the path, and burn their camp!
  - new: The third attack is beaten too, and they have nobody left. Now go down the path and burn their camp!
- line 42
  - old: They send everybody they have, with matchlocks in front.
  - new: They send everybody they have, with guns in front.
- line 84 (too long)
  - old: Smoke stands over the empty camp. ${g.stats[0].lost} of your men are dead. The others are already carrying stones back up to the bends.
  - new: Their camp is empty. ${g.stats[0].lost} of your men are dead. The others are carrying new stones up the hill.
- line 109 (too long)
  - old: Go round a wing and strike it from the side or from behind. Then ride clear, let the horses breathe, and strike again from another side.
  - new: Strike from the side or from behind. Then ride away, let the horses rest, and strike again.
- line 139
  - old: has formed again and rides back into the line. Strike it a second time, and it will not come back.
  - new: is back in the line. Beat it a second time, and it will not come back.
- line 150 (too long)
  - old: gives way and falls back behind the centre. Do not follow it into the matchlocks! Ride clear, let the horses breathe, and gather.
  - new: falls back. Do not follow it: guns are waiting there! Ride away and let the horses rest.
- line 158
  - old: The horses are blown. Away from the line, and let them breathe!
  - new: The horses are out of breath. Ride away from the enemy and let them rest!
- line 171
  - old: The horses are blown: ride clear
  - new: The horses are tired: ride away and rest
- line 178 (too long)
  - old: Dust hangs over the road to Miraj. ${g.stats[0].lost} of your riders are dead. The others are already asking where you will lead them next.
  - new: The enemy rides away to Miraj. ${g.stats[0].lost} of your riders are dead. The others ask where you will ride next.

### shivaji_pune.js

- line 32 (too long)
  - old: Stay close to the wedding until midnight. Behind the house, in the kitchen wall, is an old bricked-up window. Let the servants out before any blow is struck.
  - new: Stay with the wedding until midnight. Then open the old kitchen window. Let the servants out before you fight.
- line 62 (too long)
  - old: Your first men walk along with the wedding by themselves, and there nobody asks who they are. Meanwhile bring the two other bands through dark lanes to the back of the house.
  - new: Your first men walk with the wedding by themselves. Lead the two other bands to the back of the house.
- line 71 (too long)
  - old: Midnight. The drums are silent, and for a moment the lanes are full of people going home. Then keep out of the light, and go to the kitchen wall behind the house.
  - new: Midnight. The wedding is over. Keep out of the light and go to the kitchen wall behind the house.
- line 91
  - old: If the round comes by, step back into the lane.
  - new: If a watchman comes by, step back into the lane.
- line 117 (too long)
  - old: A blow at the window, and he is out. Three of his fingers are left behind. He will not sleep well in this town again. Now home, by the road to the south-west!
  - new: He has jumped out of the window, and he has lost three fingers. Now home, by the road to the south-west!
- line 131 (too long)
  - old: Horsemen have ridden round the town. They are shutting the main street in the west. Keep to the lanes by the river!
  - new: Horsemen are closing the main street in the west. Use the small lanes by the river!
- line 162 (too long)
  - old: Shivaji and ${T.home - 1} of his men are on the road into the hills. Behind them the drums are still beating, and everybody in the camp is looking for them somewhere else.
  - new: Shivaji and ${T.home - 1} of his men are on the road into the hills. The camp is looking for them somewhere else.
- line 163 (too long)
  - old: Somebody who had no weapon lies on the kitchen floor. You came for the Khan and not for his household. This is not the night you wanted.
  - new: Somebody without a weapon was killed. You came for the Khan, and not for the people who work for him.
- line 163 (too long)
  - old: Shaista Khan reaches the camp unhurt. By morning there are four times as many guards, and no wedding will ever pass that house again.
  - new: Shaista Khan has reached the camp unhurt. From now on four times as many guards will watch him.

### shivaji_rain.js

- line 22
  - old: Send the first litter out to be found. When the riders have gone after it, bring Shivaji out by the other way.
  - new: Let the enemy find the first palanquin. When their riders follow it, bring Shivaji out by the other way.
- line 41 (too long)
  - old: Heavy rain hides you, and in a lull they see further. The riders wait on the ridge in the west. Whoever is found first has them all behind him.
  - new: Heavy rain hides you. In light rain they see further. The riders in the west follow whoever they find first.
- line 50
  - old: Shivaji’s litter is found! The riders are coming. Cut a way through!
  - new: They have found Shivaji’s palanquin! The riders are coming. Fight your way through!
- line 50
  - old: They have found the litter of Shiva Kashid. Horns on the ridge: all the riders go after it!
  - new: They have found the palanquin of Shiva Kashid. All their riders go after it!
- line 53 (too long)
  - old: They have held up a lamp and seen the wrong face. The riders turn round, and now they search for the right one!
  - new: They have seen that it is the wrong man. Now the riders are looking for Shivaji!
- line 72
  - old: They have opened the litter. “Shivaji is ours!” Nobody contradicts them, least of all the man inside.
  - new: They have opened the palanquin. “We have Shivaji!” they shout. The man inside does not say no.
- line 78
  - old: Shivaji takes the other litter
  - new: Shivaji takes the other palanquin
- line 79
  - old: Shivaji sits in the litter at the
  - new: Shivaji sits in the palanquin at the
- line 83
  - old: He sits in the litter from the
  - new: He sits in the palanquin from the
- line 84
  - old: Way still to go: ${Math.max(0, Math.round((far(king, EXIT) - 5) * 0.045 * 10) / 10)} km as the crow flies
  - new: Still to go: ${Math.max(0, Math.round((far(king, EXIT) - 5) * 0.045 * 10) / 10)} km
- line 93 (too long)
  - old: Behind you the lamps of the ring grow small. ${g.task.taken ? 'Shiva Kashid did not come back.' : 'The other litter is still somewhere out in the rain.'} And there are hoofbeats on the road.
  - new: You are out. ${g.task.taken ? 'Shiva Kashid did not come back.' : 'The other palanquin is still out in the rain.'} Riders are already behind you.
- line 94
  - old: The right litter
  - new: They have Shivaji
- line 94
  - old: A lamp is held up, and this time it is the right face. Siddi Jauhar has him brought in with all courtesy.
  - new: This time it is the right man. Siddi Jauhar has him brought in, and treats him politely.
- line 113 (too long)
  - old: Stand in the pass, not before it. Send tired men back to the resting place behind it, and bring rested ones forward.
  - new: Stand in the pass, not in front of it. Send tired men back to rest, and bring rested men forward.
- line 154 (too long)
  - old: The sound rolls through the valley, and for a moment both sides stand still. ${n} of your men can still stand. Shivaji is safe.
  - new: Both sides stop and listen to the guns. Shivaji is safe. ${n} of your men can still stand.
- line 174 (too long)
  - old: Dust over dry ground means that they are digging. Put men at the north-eastern tower to dig against them, or build a second wall behind it.
  - new: Dust means that they are digging. Put men at the north-east tower to dig too, or build a second wall.
- line 189 (too long)
  - old: Three heavy guns, and behind them more tents than you can count. When it rains, no gun fires, theirs or yours. Use those hours.
  - new: They have three heavy guns. When it rains, no gun can fire, neither theirs nor yours. Use that time.
- line 204 (too long)
  - old: Dust rises over the bare ground in the north-east, though nobody walks there. They are digging towards the tower!
  - new: Dust rises in the north-east, but nobody walks there. They are digging a tunnel towards the tower!
- line 204
  - old: They have begun a new gallery.
  - new: They have begun a new tunnel.
- line 205
  - old: You have broken into their gallery and let the water of the ditch in. They must begin again.
  - new: You have broken into their tunnel and let water in. They must begin again.
- line 214 (too long)
  - old: The second wall stands: earth, beams and doors from the houses. If the tower goes, they will find themselves in a trap.
  - new: The second wall is finished. If the tower falls, they will run into a trap.
- line 225
  - old: A storming party runs for the broken wall.
  - new: Their soldiers run for the broken wall.
- line 225
  - old: A storming party comes for the gate, with axes and beams.
  - new: Their soldiers come for the gate, with axes and beams.
- line 239
  - old: You need at least ${least} to march out
  - new: With fewer than ${least} you lose the fort
- line 244 (too long)
  - old: The gate opens, and you march out with ${soldiers(g, 0).length} men. ${g.stats[1].lost} of theirs lie before one small fort on the plain. The officers of the Khan look at you, and then at the wall, and shake their heads.
  - new: You march out with ${soldiers(g, 0).length} men. The small fort has cost the Khan ${g.stats[1].lost} soldiers, and his officers shake their heads.
- line 245
  - old: You send out a messenger to ask for terms.
  - new: You send a messenger to say that you give up the fort.

### shivaji_sinha.js

- line 24 (too long)
  - old: Bring your men to the ropes and climb in silence. Keep away from the lamps, then fight your way to the gate and open it for Suryaji.
  - new: Climb the ropes quietly and keep away from the lamps. Then open the gate from inside for Suryaji.
- line 49 (too long)
  - old: Softly. Two men are on the rock already, and they have let down a rope. Whoever stands at its foot goes up, one after the other.
  - new: Quietly. Two men are up already and have let down a rope. Stand at its foot, and you climb one by one.
- line 68 (too long)
  - old: A sentry has cried out. Torches everywhere, and Uday Bhan is calling his men. Now there is no way back. To the gate!
  - new: A guard has seen you! Uday Bhan is calling his men. There is no way back now. To the gate!
- line 91 (too long)
  - old: Uday Bhan has fallen, sword in hand. Those of his men who are still in the dark hear nobody command them any more.
  - new: Uday Bhan has fallen, sword in hand. His men have nobody to lead them now.
- line 101
  - old: Open the gate from inside: three men, and more than the enemy has there
  - new: Bring at least three men to the gate, and more than the enemy has there
- line 102
  - old: The garrison: ${foes} men. At ${Math.floor(T.n * 0.3)} they give up
  - new: Enemies in the fort: ${foes}. They give up at ${Math.floor(T.n * 0.3)}
- line 103
  - old: Tanaji’s men waver: bring Suryaji to them
  - new: Tanaji’s men want to run: bring Suryaji to them
- line 108 (too long)
  - old: The gate is yours, and a burning hut on the hill tells the king that the fort is taken. He does not know yet what it cost.
  - new: A burning hut on the hill tells Shivaji that the fort is taken. He does not know yet that Tanaji is dead.
- line 108 (too long)
  - old: The gate is yours, and a burning hut on the hill tells the king that the fort is taken. Tanaji sits down on the wall beside his brother. In truth he did not live to see it.
  - new: A burning hut tells Shivaji that the fort is taken. Here both brothers live. In truth Tanaji died that night.

### shivaji_storm.js

- line 21 (too long)
  - old: Hold Vajragad as long as it can be held. When the guns stand before your wall, gather your men round Murar Baji: once, and only once, you can surprise them.
  - new: Hold Vajragad as long as you can. When their guns are near your wall, attack them once with Murar Baji.
- line 50 (too long)
  - old: Vajragad is lost, on day ${day(g)} of the siege. They are bringing the guns down to our wall. Everybody into the great fort!
  - new: Vajragad is lost on day ${day(g)}. They are bringing the guns to our wall. Everybody into the great fort!
- line 58 (too long)
  - old: The first gun stands before the wall. While it is quiet they sleep beside it. If we go out, then all together, and only once.
  - new: The first gun stands at our wall, and its men sleep beside it. We can surprise them, but only once.
- line 67
  - old: All three guns are dumb! Without them nobody will storm for a while. Back behind the wall!
  - new: No gun can fire now! For a while nobody will attack. Back behind the wall!
- line 67
  - old: The second gun is dumb! Without their guns they will not dare to storm for a while.
  - new: The second gun cannot fire now! For a while they will not dare to attack.
- line 67
  - old: A nail in the touch-hole, and the gun is dumb!
  - new: A nail in the small hole where it is lit, and the gun cannot fire!
- line 86 (too long)
  - old: Shivaji’s riders tried to reach us in the night. They were beaten off, but the besiegers have been in the saddle until morning. Nobody storms the wall today.
  - new: Shivaji’s riders came in the night but could not reach us. The enemy is tired, and nobody attacks today.
- line 90
  - old: A storming party comes along the ridge to the wall.
  - new: Their soldiers come along the ridge to the wall.
- line 103, 114
  - old: The great sortie
  - new: The great attack
- line 114
  - old: The great sortie: once, with 12 men round Murar Baji
  - new: The great attack: only once, with 12 men round Murar Baji
- line 111
  - old: Hold Purandar until the terms are made: day ${day(g)} of ${DAYS}
  - new: Hold Purandar until there is peace: day ${day(g)} of ${DAYS}
- line 112
  - old: ${dumb.length} of 3 guns nailed up. They speak again in ${clock(Math.max(0, Math.min(...dumb.map((u) => u.nailed)) - g.time))}
  - new: ${dumb.length} of 3 guns nailed up. They fire again in ${clock(Math.max(0, Math.min(...dumb.map((u) => u.nailed)) - g.time))}
- line 120
  - old: The terms are made
  - new: There is peace
- line 120 (too long)
  - old: A rider comes up the slope with a white cloth. Shivaji and Jai Singh have agreed. ${n} of your men stand at the wall. The man who led them is not there to hear it.
  - new: Shivaji and Jai Singh have made peace. ${n} of your men stand at the wall, but Murar Baji is dead.
- line 120 (too long)
  - old: A rider comes up the slope with a white cloth. Shivaji and Jai Singh have agreed. Murar Baji and ${n - 1} of his men hear it standing at the wall. In truth he did not live to see that day.
  - new: Shivaji and Jai Singh have made peace. Here Murar Baji and ${n - 1} men live. In truth he died before that day.
- line 121 (too long)
  - old: Their flag goes up over the hall before Shivaji has finished his letter. Now he has nothing left to bargain with.
  - new: The fort fell before Shivaji could make peace. Now the enemy will ask for much more.
- line 121
  - old: Too few are left to hold it, and the gate is opened. The terms will be harder now.
  - new: Too few are left to hold the wall, and the gate is opened. Now peace will cost Shivaji more.

### shivaji_umber.js

- line 26 (too long)
  - old: Let the whole column walk into the gorge before you give the sign. Then hold three places: the barrier, the pool, and the way back.
  - new: Wait until the whole army is in the gorge. Then hold three places: the barrier, the pool and the way back.
- line 48 (too long)
  - old: There they come. Move your bands along the edge of the forest, and let them pass. When the last of them is in the gorge, let the drums speak.
  - new: There they come. Hide at the edge of the forest and let them pass. When all are in the gorge, beat the drums.
- line 100
  - old: Let the drums speak
  - new: Beat the drums
- line 61 (too long)
  - old: No answer. Rai Bagan rides back, and they take up their weapons again. Men who have nothing left to hope for fight hard.
  - new: You gave no answer. Rai Bagan rides back. Now they have no hope left, and they will fight harder.
- line 67
  - old: The way back is shut. Now they are in the bag.
  - new: The way back is shut. Now they are in the trap.
- line 75 (too long)
  - old: Rai Bagan to Kartalab Khan: “You have led the army into the forest of a lion. I told you so.” He does not answer yet.
  - new: Rai Bagan says to Kartalab Khan: “You have led us into a lion’s forest. I told you so.”
- line 76
  - old: She asks for terms.
  - new: She asks for peace.
- line 109
  - old: Rai Bagan asks for terms. She waits
  - new: Rai Bagan asks for peace. She waits
- line 100
  - old: Accept her terms
  - new: Let them go home
- line 110
  - old: Hold with ${HELD} men each: barrier ${T.held[0] ? 'held' : 'open'}, pool ${T.held[1] ? 'held' : 'open'}, way back ${T.held[2] ? 'shut' : 'open'}
  - new: ${HELD} men each: barrier ${T.held[0] ? 'held' : 'open'}, pool ${T.held[1] ? 'held' : 'open'}, way back ${T.held[2] ? 'shut' : 'open'}
- line 116
  - old: The terms of the Tigress
  - new: Peace with the Royal Tigress
- line 116 (too long)
  - old: They leave the carts and the war chest, and then they leave the forest. ${n} soldiers of the emperor walk home tonight who would not have walked home tomorrow. Your men have shown them where the pool is.
  - new: They leave their carts and their money. ${n} of the emperor’s soldiers may drink, and then walk home alive.
- line 117 (too long)
  - old: The barrier is broken, and the column pours out into the open land. Down there it is what it was before: a great army.
  - new: The barrier is broken, and they reach the open land. There they are a great army again.

## 2. The names on the buttons
From `js/data.js` and `js/improve.js`. Names that are not listed are clear and can stay.

### Names
| Now | Better | Why |
|---|---|---|
| Patti Spearman | Spearman | Nobody knows the word. It can stand in the text: “Patti is the old Indian word for a foot soldier.” |
| Longbowman, Archery Yard “trains longbowmen” | Archer | The word makes one think of England. The desc already says that the bow is as tall as the man. |
| Royal Guardsman (age 2) and Chola Guard (age 3) | Royal Guard and Chola Spearman | Two guards in one building, and they do different work: one is strong in close combat, the other is best against horses and elephants. The text on the Nagar Age says only “the Guardsman”: use one name. |
| War Elephant and Tower Elephant | War Elephant and Elephant Archers | “Tower” sounds as if it attacks towers, and there are an Archer Tower and a Watchtower too. The archers are what is new. |
| Matchlock Man | Musketeer, or keep it | If it stays, the text must say what a matchlock is; see below. |
| Armoured Savar | Armoured Horseman | “Savar” only means rider. It can stand in the text. |
| Elephant Stockade | Elephant Yard | “Stockade” is a hard word, and in the battles it means a wooden wall around a fort. Goes well with Archery Yard. |
| Rampart | Wall | Every message in the battles says “wall”. |
| Farm, “Rice field”, and “Fields give 15% more” | Rice Field | Three names for one thing. The name should be the word that the improvement uses. |
| Better Gun Carriages | Stronger Cannon Wheels | “Carriage” is a coach to a child. The button beside it says Cannon, so say Cannon here too. |
| Supply Cart and Grain Cart | Enemy Grain Cart and Grain Cart | Both carry grain; one is theirs and one is yours. They never stand in the same battle, so this is not urgent. |
| Litter | Palanquin | As agreed. The key `litter` can stay. |
| Muizz ad-Din of Ghor, in the battle of Naiki Devi | Muhammad of Ghor | It is the same man, but every text of that battle calls him Muhammad of Ghor. The button there should say so too, for instance with a name given in `naiki.js`. |
| Gram, Nagar, Kila, Shahi Age | Keep the names | They are good, but a player should learn once what they mean: village, city, fort, royal. See the texts below. |
| Covered Trench | Keep | Clear with the new text below. |

If a name changes, look for it in the battles, in the texts of the ages and in `docs/hindi.md` too.

### Descriptions
Same facts, fewer hard words, at most 110 letters. Words that were too hard: van, infantry, parapet, forked rest, mail, plate, stockade, garrison, bearers, struck (of a tent). “Van” is the worst: today it is a car.

| Key | New text |
|---|---|
| spearman | Cheap foot soldier. Strong against horses, chariots and elephants. Weak against swords and arrows. |
| archer | Shoots far with a bamboo bow as tall as he is. Weak when the enemy is close. |
| chariot | An archer in a chariot with two horses. Fast, and shoots from far away. |
| elephant | Tramples foot soldiers and breaks walls. Slow and costs a lot. |
| guardsman | The empire’s best foot soldier, with armour, a broad sword and a shield nearly as tall as he is. |
| warelephant | Archers shoot from its back. Hard to stop. Keep foot soldiers in front of it. |
| rajput | Heavy rider with a straight sword. Beats archers and swordsmen. Keep him away from spears. |
| matchlockman | Banduqchi: a soldier with a long gun, lit by a glowing cord. Hits very hard, loads very slowly. |
| savar | Man and horse wear armour. Arrows hardly hurt him, and he is good against guns. |
| cannon | Breaks walls and groups of soldiers from far away. Oxen pull it. Helpless when the enemy is close. |
| phalangite | Macedonian foot soldier with a very long pike. Strong from the front, slow, and weak against arrows. |
| prithviraj | You, king of the Chauhans, with your bow. If you fall, the battle is lost. Rest, and your wounds heal slowly. |
| govindrai | Leads the front of your army from the back of his elephant. |
| kadambavasa | Your first minister. He led the armies while you were a boy, and the foot soldiers trust him. |
| samudragupta | You. Your father chose you as king. If you fall, all is lost. Rest, and your wounds heal slowly. |
| naiki | You, with your son, the king, beside you. Whoever sees him fights better. If you must flee, all is lost. |
| bijapurhorse | Heavy rider of the Sultan. Very strong on open ground, weak in the forest. |
| murarbaji | Murar Baji Deshpande, commander of Purandar. If he falls, the fort fights on, but it can no longer attack. |
| netaji | Leader of your riders, and the fastest rider of the hills. |
| kartalabkhan | An Uzbek general of the emperor. He chose this forest path so that nobody would see him. |
| raibagan | Savitribai of Mahur, the Royal Tigress. She leads her family’s soldiers and warned Kartalab Khan. |
| dilerkhan | Afghan general of the emperor, and a very good archer. He was the one who wanted to take this fort. |
| litter | Two men carry a closed chair. Nobody sees who is in it. It is lost if only enemies stand round it. |
| siegegun | It breaks walls by day. By night its crew sleeps: ride out and nail it up, so that it cannot fire. |
| stonethrower | Throws heavy stones at gates, far but slowly. It is dry wood: men with torches can burn it. |
| muhammadshah | A Mongol, a Muslim, and Hammira’s guest. This war is about him, and he will not leave his host. |
| supplycart | Grain for the enemy’s camp. Beat its guards and ride up to it: the driver runs, and the grain is yours. |
| town | Royal Hall: the heart of your kingdom. Trains villagers, and they can bring everything here. |
| storehouse | Villagers bring wood, stone, gold and food here. Build it near trees and stone. |
| farm | One villager harvests rice here until the field is used up. |
| barracks | Trains foot soldiers. |
| elephantpen | Trains war elephants, and later builds cannon. (27 December: engines and cannon have a yard of their own, the Siege Yard; the Elephant Yard trains war elephants.) |
| wall | Choose where it begins and ends. Villagers build it piece by piece. Elephants and swords can break it. |
| gate_x, gate_y | Opens for your own people. Enemies must break it. You can put it into a wall. |
| beacon | A big fire that warns everybody far around. Dry wood on a stone platform, ready to be lit. |
| stoneheap | Big stones above the path. Put one man beside them and roll them down when the bend is full. Works once. |
| camp | Tents, a fire and grain for the day. It can be packed quickly and put up again somewhere else. |
| trench_x, trench_y | Under its roof they dig towards the wall, to blow it up with gunpowder. Break its front end by night. |
| wonder | Keep it standing for eight minutes and you win. Enemy soldiers close to it stop the clock. |
| Nagar Age (`AGES`) | The age of cities. Brick and stone make all buildings a quarter stronger. New: Royal Guard, Elephant Archers. |
| Kila Age (`AGES`) | The age of forts. Granite makes all buildings stronger again. New: Rajput Horseman, Chola Spearman. |
| Shahi Age (`AGES`) | The royal age. Buildings are stronger still. New: Matchlock Man, Armoured Horseman, Bronze Cannon. |
| carriage (`js/improve.js`) | Strong wheels and a strong frame keep the cannon steady. |
| wootz (`js/improve.js`) | Swords and spears of wootz, the hard Indian steel that was famous in many countries. |
| strings (`js/improve.js`) | Well twisted strings, for all soldiers who shoot arrows. |

### Right for its time and place?
This comes from the notes in `docs/` and from memory. Nothing new was looked up.

- **War Chariot:** nothing in `js/data.js` takes it away in later ages, so it can still be trained beside cannon. Chariots had gone out of use in war long before the Kila Age (from memory). Better: no new chariots from the Kila Age on; those that are there stay.
- **Longbowman:** the long bamboo bow is right for the early ages; the Greek writers describe it. Only the name sounds English.
- **Horseman:** `docs/characters.md` says that the early rider has no stirrups, and Stirrups can be bought only in the Kila Age. That fits. Please keep it so when the picture is changed.
- **Tower Elephant:** Greek writers put archers on Indian elephants. Whether they already stood in a wooden box in Maurya times is not known to us. One more reason for the name “Elephant Archers”.
- **Wootz Blades:** the steel is old and Indian, the word “wootz” is a later English spelling. Good with the explanation above.
- **Royal Guard:** big shield and broad sword stand in the Greek reports. The iron helmet and the laced armour are not proved for Maurya times, so the new text says only “armour”.
- **Great Stupa:** it is holy to Buddhists. It is right that nobody can harm it. The old words “holding the ground around it” sound like a fight over it; the new text says only that enemy soldiers close to it stop the clock.
- **Kosala against Magadha** in every age: right for the first age only. `TALES` in `js/main.js` still names both for about 1000 and 1600 CE. Two names of those times would be better, or simply “your kingdom” and “your neighbour”.
- **Muhammad Shah** in the battles of Hammira is a Mongol of about 1300. The Mughal emperor in the coming legend of Bajirao has the same name; say “Emperor Muhammad Shah” there.
- **Skanda** (general of Prithviraj) and **Skandagupta** (emperor, coming legend) are two people, 700 years apart. No change needed.
