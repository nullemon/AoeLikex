# The campaigns walked by clicks (campaigns_walk.patch)

Code walked: 98127b82 (Version 71); the patch also applies to 33ec1575. Version marks not stamped.
All 69 battles of the 16 campaigns at 1366x768 (with ?all): campaign map, battle chosen on the map, Begin, story before
(read through once per campaign, skipped otherwise), the battle, a forced victory, end page and Statistics, Next battle to
the map, then a forced defeat, The history, Play again. Once per campaign: saved, page closed, Continue. Again at 1920x1080:
Hydaspes, Haldighati, Pratapgad, Panipat. Also a file check of every story: pictures, recordings, spoken words against text.
End pages: render-out/walk/end_01..06.jpg (victory and defeat of every battle).

## Mended
- An end page could begin "0 of the riders were dead" (also "0 men lay dead", "took 0 carts"): a count of nothing is now
  said in words ("None of the riders", "No men"). js/main.js, one line for all battles.
- The Last Ride, true story: the text said "the Maharaj rested", the narrator says "he rested". The text follows the voice.

## Found in order
No console error, no missing file, no missing picture or portrait; every story and recording belongs to its battle; Next
battle opens the map at the right chapter; Continue comes back to the right battle and time; after the last chapter the map
of all campaigns; no story speaks to the player as the person (only quotations say "you").

## Left, small
- Hydaspes small map: the three ford names crowd each other and the camp's ring covers "Ford at the camp".
- Kumbhalgarh: the name over a place on the land ("... seen here") can lie behind the goals at the top left.
- "A Night in Pune" would print "-1 of his men" if it were won with nobody home; only the test hook can do that.
- tools/tests/campaign_screens.cjs stops at a click on a hidden element (it predates the carved boards); not mended.
- Not judged by eye: the voices themselves (headless), and the drawings beyond a sample.
