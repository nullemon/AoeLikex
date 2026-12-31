# ends.patch

Apply after task_lines.patch. Made on 33ec157 + task_lines; also applies cleanly on 29ea2905 (Version 75) + task_lines.

The failing checks
- Mostly the tests were older than the battles: "without one order it is lost" stopped at 1600 s, now 2700 s (45 min);
  the Chittor mason check counted the village's villagers as masons; Mahoba lacked T.guard; Udayagiri's panel text had changed.
- One battle was wrong: Gagron on Easy took 54 min to end with no order (the Maharana alone kept stepping back and healing).
  Now: defeat after 3 min with no soldier left (end code 'alone', with its own words and next-time line). 35 min.
- No orders, 69 battles x Easy/Standard/Hard (seed 1, on 33ec157): all 207 end in defeat. The latest was Gagron Easy;
  the next latest 44.8 min (Purandar Easy).

Marks: camp of Afzal Khan (pratapgad), camp of Ulugh Khan (stone), the last post (dewair), the new camp (lasthunt).

End pages (every battle, victory and each kind of defeat, statistics, 1366 and 1920)
- After a defeat the opened history ran out of the leaf in 11 battles: it now takes the place of the two defeat lines.
- Gagron, Khatoli, Dholpur, Bayana: the statistics leaf said the title twice.
- Chittor: the win text claimed every gap was closed, also after a night with the wall open.

Seen and not changed
- played.mjs, "open match: with nothing of the kind near he waits..." and "told once": fail on Version 75 without any patch.
- The true stories are spoken (recorded), so their words are as before. Names there without a title at first mention include
  Jaimal Rathore and Patta Chundawat (chittor), Man Singh (gogunda, haldighati), Babur (khanwa, bayana, dholpur).
