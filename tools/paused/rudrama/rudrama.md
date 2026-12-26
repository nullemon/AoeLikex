# Handover: release of the seven battles of Rani Rudrama Devi, Samrat Skandagupta, King Yashodharman. STOPPED on the lead's order, 26 Dec 17:30 (the new campaigns become "Coming soon")
S = /tmp/claude-0/s/147468862314/scratchpad. Battles: orugallu, warangal, chandupatla, bareearth, granaries, risthal, sondani. **Not ready for release**: see "Open".

## Saved
| file | what | md5 |
|---|---|---|
| S/rudrama.patch | 46 text files (code, lands, texts, tests) | 7e2e69e957a0aab9fb803cc697656dc3 |
| S/rudrama-tools.patch | 7 files: the Blender dress files of the figures (heroes.py, footheroes.py need vengi.py and rajendra.py, so dress of the Chola battles comes along) and figure_sheet.py | cbcdf79a5b4455ef1eaad136b785168c |
| S/rudrama-files/ | 147 files in their places (files.txt, MD5SUMS), mani.txt + mani_entries.json (18 figures), stories_add.json, index_add.json, spoken_texts.json | MD5SUMS |
| S/rudrama_put.py [--check] | copies the files and adds the entries to the working manifest, stories.json, index.json; only --check was ever run | |
Base: made on a401856, both patches pass `git apply --check` on c4c5804. They also fit after S/lachit.patch as it was at 16:52 (tested for rudrama.patch only).
In it: branch claude/build-rudrama up to **584c20f** (2defaae + the balance commit of Warangal and bareearth). NOT in it: everything after that (13dfd3e was on the branch at 17:30).
**The patch puts the three campaigns into the menu as playable (js/campaigns.js). For "Coming soon" leave that hunk out or change it.**
Left out: figures and flags of the Chola battles (8 figures; teluguchoda, gajapati), docs/figures/NOTES.md (own part is docs/figures/rudrama.md), whole manifest, index.html, version marks.

## My own changes beyond the branch
- True stories: one sentence in each says what the game made up. Hint of warangal "more than three hundred years later". Skandagupta: "If he is badly wounded, all is lost" (before: "If he falls", a fault for texts.mjs); "We thought that we had lost the prince".
- docs/writing/drawings.json: paragraphs carry the new words. docs/pronunciation.md: Amba-deva, Amba-deva's (same sounds as Ambadeva).
- js/data.js: King Toramana and King Mihirakula in the figure of hunachief (before: a Greek companion), hunarider in that of hunaarcher. js/flags.js: ranks, so that only the leader shows a flag. Not yet looked at in a browser.
- picture scripts of the tests use g.map.off, not 29. S/bigland_new.patch (wide lands, other agent) is to go on after rudrama.patch.

## Tests
On f1d386c + 2defaae + my texts, before the balance commit and before my data.js/flags.js changes: quiet, siege, people finished "all well" (quiet: only its last lines seen).
On a401856 + patch: texts 1416 compared, 0 faults; drawings all well; land.mjs all seven exit 0; orugallu good plan Standard seed 1 victory (6:14).
campaign.mjs: stopped at the 90 s limit, no fault up to there, no result. NOT RUN: good plan of the other six, doing nothing for all seven, any browser start at 1920x1080 (no screenshot exists), quiet/siege/people on the final patch.

## Recordings
All 14 texts needed one: the stories had none, each old truth recording has other words. Done (spoken with the unchanged tell.py, sentences equal to the text, NOT listened to or checked by check.py): orugallu_story, warangal_story, granaries_story.
Missing 11: sondani, bareearth, risthal, chandupatla _story; all seven _truth. The old truth recordings in the shared working tree (assets/voice/stories, untracked) do not fit the texts: do not release them.
To go on (13dfd3e and 781a303 on the branch are small: js/missions/rudrama.js one line, tools/tests/mouse_play.cjs). Recording: S/rudmerge/telr.py <S/tell/model> <keys> writes to S/rudmerge/rec (it reads names from S/rudmerge/tree/docs/pronunciation.md: make tree again first), about 1 to 2 minutes each.

## Drawings and pages
All 43 drawings are there and seen on overview sheets (webp pairs in rudrama-files/assets/story). The 14 page files (x.json, before_x.json) are NOT made: tools/story/chapters.py needs the recordings. S/rudmerge/pages.sh does it (never run; wants S/rudmerge/tree and S/rudmerge/pages, the latter = the webp files of rudrama-files).
Weak drawings: bareearth_story_3 (the prince lies flat on his belly at the servant's feet: can be taken for a fallen man, draw again); chandupatla_truth_2 (saddle, sword and shawl on a bier with mourners: no body, but a funeral); risthal_truth_3 (legs of Toramana tangled with the table); sondani_truth_1 (the two pillars end above the ground). In the drawings the old Rani rides, in the game she is carried in a chair.

## Figures (all 18 looked at enlarged, 5 directions standing)
No religious sign, no cross, no hooked cross; the cloth patterns are rhombs and flowers, shields have four studs.
- King Yashodharman and King Prakashadharma have NO figure of their own: they ride in Emperor Samudragupta's.
- Samrat Skandagupta: the white parasol sits directly behind and above his head; from the front near to a disc behind the head, from behind it hides him. Should be higher.
- Old Rani: round red chair back behind her head and shoulders; reads as a chair. Rani Rudrama Devi: parasol well above her, clear.
- Gundaya Nayaka, Ambadeva, Mallikarjuna share one pose, told apart by colour and horse only. Kings Toramana and Mihirakula and the nameless Huna leader look the same.
- hunalancer nearly all red in the red owner's colour; Huna horses wear rich Indian harness; stirrups are too early. enemychief: mail, steel cap, long red cloak, looks like a western knight.
- No busts (pictures at the bottom of the screen) for any of the 18.
