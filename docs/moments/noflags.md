# Pictures without flag posts: which figures are done (order 21)

State 31 December, 04:20 UTC, on the branch `claude/vigilant-bell-0fwbxz`. All sheets are done. "Done" means: rendered without the post, packed, looked at from all eight sides in the packed PNG files, and pushed with a manifest that works.

**Done**
- `kosa`, `kosa_lost`
- `bachari`, `bachari_laden`, `bachari_hurt`, `bachari_lost`
- `fisher`, `fisher_laden`, `fisher_hurt`, `fisher_lost`
- `galbat`, `galbat_h`, `galbat_hurt`, `galbat_lost`, `galbat_lost_furled`
- `rivghurab`, `rivghurab_hurt`, `rivghurab_lost`, `rivghurab_lost_furled` (its awning is now in the side's colour)
- `prithviraj`
- `mansingh`
- `alha`
- `chariot`
- `prince`
- `bhaddasala`
- `nilaraja`

**`noflags.jpg`, looked at row by row (five directions each):** kosa seen, bachari seen, bachari_laden seen, bachari_hurt seen, fisher seen, fisher_laden seen, fisher_hurt seen, galbat seen, galbat_h seen, galbat_hurt seen, rivghurab seen, rivghurab_hurt seen, kosa_lost seen, bachari_lost seen, fisher_lost seen, galbat_lost seen, galbat_lost_furled seen, rivghurab_lost seen, rivghurab_lost_furled seen, chariot seen, prince seen, bhaddasala seen, nilaraja seen, prithviraj seen, alha seen, mansingh seen.

**To take in together with them:** `guardsman` and `cholaguard` (their blow was three hundredths too small) and `prithviraj` once more (his fallen horse was a little too light in Version 117).

# The pennon on the lance (Version 120)

The owner saw a small red pennon on a spear at Haldighati, about 5:01 of play. Two people of Mewar carry one there: `hakimkhan` (Hakim Khan Sur) and `pratap` (Maharana Pratap). Both are drawn anew without it, every picture, in the colours of their old sheets; lance, dress and faces are the same.

**Version 123: off for the other 45 as well**, without drawing them anew: `abdulaziz`, `aliquli`, `amarsingh`, `anandrao`, `asafkhan`, `azizkoka`, `bahlolkhan`, `bajirao`, `bazbahadur`, `dewaircommander`, `farmuli`, `fazlkhan`, `ghuridlancer`, `humayun`, `husain`, `ikhlaskhan`, `jagannath`, `kartalabkhan`, `mahdi`, `mahmudbahmani`, `mahmudkhalji`, `makhan`, `malharrao`, `marathahorse`, `maruf`, `mirhasankhan`, `muizz`, `mujahidbeg`, `murad`, `nagasena`, `netaji`, `nusratkhan`, `prataprao`, `qaimkhan`, `rahim`, `ranmastkhan`, `ranojishinde`, `rustamzaman`, `savar`, `seleucus`, `shadikhan`, `suhail`, `tiredrider`, `ulughkhan`, `yusufadil`.

How: `tools/blender/unpennon.py` poses every picture of a sheet once more and asks with rays which points are pennon, what stands behind it and where its shadow lay alone. Those points are cleared in the finished PNG file; only where horse or rider stand behind the pennon a small piece is rendered (`find`, `twin` for the few places that show a picture from further back in the row, for the gallop `gait`, for the falls of the soldiers `fall`, then `cut`). Everything else in a sheet stays point for point, and the manifest is not touched. The riders `azizkoka`, `dewaircommander`, `ranmastkhan`, `shadikhan` and `tiredrider` need the models of the branch `claude/figures-1`, as described in docs/continue/tools/heroes/README.md. About one minute a direction on one core. New pictures have no pennon by themselves.

# The heroes' three moments: which are finished

State 31 December, 10:05 UTC, on the branch `claude/vigilant-bell-0fwbxz`: **the whole row is done**, 108 heroes and named riders on horse or elephant. Finished means: rendered, packed, every old picture unchanged, the side and front views looked at in the packed PNG files, and pushed. The rider `lodihorse`, a soldier, has them too.

`abdulaziz`, `ajja`, `akbar`, `akbarboy`, `alexander`, `alha`, `aliquli`, `amarsingh`, `anandrao`, `asafkhan`, `ashoka`, `azizkoka`, `babur`, `bahirji`, `bahlolkhan`, `bairamkhan`, `bajirao`, `bangash`, `bazbahadur`, `bhamashah`, `bhoj`, `bhuvanaika`, `birnarayan`, `chandragupta`, `chandraguptaking`, `daudkhan`, `dewaircommander`, `dilerkhan`, `duda`, `durgavati`, `farmuli`, `fazlkhan`, `ganapati`, `govindrai`, `hakimkhan`, `hambirrao`, `hammira`, `harsha`, `hasankhan`, `hastivarman`, `humayun`, `husain`, `husainmirza`, `ibrahimlodi`, `ikhlaskhan`, `ikhtiyar`, `ismailadil`, `jagannath`, `jalaluddin`, `jhala`, `kalingaking`, `kartalabkhan`, `kelhana`, `khanofkara`, `kirtipala`, `krishnadevaraya`, `mahdi`, `mahmudbahmani`, `mahmudkhalji`, `makhan`, `malharrao`, `mangalesha`, `mansingh`, `maruf`, `medini`, `mirhasankhan`, `muhammadshah`, `muizz`, `mujahidbeg`, `murad`, `nagarjuna`, `nagasena`, `naiki`, `netaji`, `nizam`, `nusratkhan`, `porus`, `pratap`, `prataprao`, `prithviraj`, `pulakeshin`, `qaimkhan`, `rahim`, `raibagan`, `ramshah`, `ramya`, `ranmastkhan`, `ranojishinde`, `rustamzaman`, `samrathemu`, `samudragupta`, `sanga`, `sangascars`, `seleucus`, `shadikhan`, `shahbazkhan`, `shivajirides`, `shivsingh`, `sidhoji`, `skanda`, `suhail`, `udal`, `ugrasena`, `ulughkhan`, `valleyking`, `virama`, `vishnugopa`, `yusufadil`.

- Archers on horseback do not charge; they rise in the saddle after the shot: `babur`, `bangash`, `dilerkhan`, `muhammadshah`, `prithviraj`.
- Without a weapon in the game, so they strike with an empty hand: `akbarboy`, `bhoj`, `duda`, `raibagan`.
- Not in this row, as before: heroes on foot, and `bhaddasala`, `nilaraja` and `prince` in their chariots.
- Sheets a little over the limit of one third: `hambirrao` ×1.35, `akbar` ×1.34, `bhamashah` ×1.35, `kelhana` ×1.36, `mangalesha` ×1.34, `shivsingh` ×1.36, `ugrasena` ×1.34, `sangascars` ×1.35, `ajja` ×1.35, `ibrahimlodi` ×1.37, `husainmirza` ×1.35.
- Not measured yet: how smoothly a fight of 200 runs with the larger sheets (`crowdfight`, `greatsheets`).
