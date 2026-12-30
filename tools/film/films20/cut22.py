"""The cut of the new trailer (order 22). Every picture begins on a beat (half a second). AT: name -> second."""
# name, second, kind (open = the opening film from that second on; game = to be filmed), from second of the opening / still, what it is
CUT = [('gate', 0, 'open', .45, 'the gate opens, through the street, over the city'),
       ('village', 6, 'game', 'village', 'a village grows through four ages, one pull back'), ('market', 11, 'game', 'market', 'a market street, near'), ('smith', 12, 'game', 'smith', 'a smith at work, near'),
       ('night', 13, 'open', 12.25, 'riders with torches; lightning at 16.0'), ('conch', 17, 'open', 30.5, 'he blows; the fires light'), ('flag', 20, 'open', 25.3, 'the red flag'),
       ('ride', 22, 'open', 17.25, 'the ride'), ('riders', 24, 'game', 'riders', 'our horsemen, same way, same size'), ('tusker', 26, 'open', 21.25, 'the great war elephant'), ('tuskers', 28, 'game', 'tuskers', 'our war elephants, same way, same size'),
       ('line', 30, 'game', 'line', 'both armies, near our men\'s backs, still. Prahaar! Hamla!'), ('charge', 34.5, 'game', 'charge', 'all ride, the camera with them'), ('tusks', 37.5, 'game', 'tusks', 'elephants throw the line down'), ('lances', 39.5, 'game', 'lances', 'the lances strike, the first row falls'),
       ('volley', 41.5, 'game', 'volley', 'two ranks, two volleys, all of the enemy fall; hold'), ('gun', 47.5, 'game', 'gun', 'the great siege gun; the camera follows the shot'), ('fall', 50.0, 'game', 'fall', 'cracks, it bulges, it comes down'), ('gap', 52.5, 'game', 'gap', 'through the dust our riders pour'),
       ('storm', 55.5, 'game', 'storm', 'the elephant in the breach, in the rain, large'), ('six', 59.5, 'game', 'six1', 'boats in battle'), ('six2', 60.25, 'game', 'six2', 'a fort at night'), ('six3', 61, 'game', 'six3', 'a hero before his men'), ('six4', 61.75, 'game', 'six4', 'monsoon over the fields'), ('six5', 62.5, 'game', 'six5', 'the Royal Hall'), ('six6', 63.25, 'game', 'six6', 'camels'),
       ('title', 64, 'open', 33.25, 'the fort lights up; the name at 66.0')]
END = 73.5; AT = {c[0]: float(c[1]) for c in CUT}; AT.update(cry=32.0, answer=33.45, name=66.0)
