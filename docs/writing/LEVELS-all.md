# Levels: every battle of the campaign menu

A measurement for the owner. **Nothing in the game was changed.**

- Game: branch `claude/wizardly-curie-rkbddg`, commit `f17c58e`. Measured on 2026-12-26, 22 games at a time.
- 69 battles, 1449 games: each battle was played 6 times (seeds 1 to 6) on Easy, Standard and Hard by its practice player with the good plan, and once on each level (seed 1) with no orders at all.
- The practice players are those of `tools/tests`: the `*_play.mjs` files, the first plan of `GOOD` for each battle. Orders every 45 steps, and the game is saved and loaded once in the middle, as the tests of the campaigns do it. The Hydaspes, Kalinga and First Tarain have no such file; they were played as `hydaspes.mjs`, `kalinga.mjs` (smart) and `tarain.mjs` (wings) play them, without the limit of real time that two of these tests have.
- "Doing nothing" means that the practice player is never asked: not one order is given.
- A game that has no end when the limit of its test is reached (15 minutes; 25 for the campaigns of Maharana Pratap, Chhatrapati Shivaji Maharaj and Prithviraj Chauhan and for the Hydaspes; 30 for Kalinga) counts as not won. Minutes are minutes in the game: the median length of the six games of a level, won or lost.
- The practice players are simple and six games are a small sample. A mark is a reason to look at a battle, not a verdict.

## What is marked

- **Standard under 5**: the good plan wins fewer than 5 of 6 on Standard.
- **Hard too easy**: the good plan wins 6 of 6 on Hard.
- **Hard unfair**: the good plan wins 0 or 1 of 6 on Hard.
- **Nothing wins**: a game without any order was won.

## In short

**Standard under 5 of 6** (4)
- The Cousin (`gudapura`): 3 of 6
- Mahoba (`mahoba`): 4 of 6
- The Eastern Gate (`kondavidu`): 4 of 6
- The Ring Around the Ring (`jaitpur`): 4 of 6

**Hard 6 of 6, too easy** (37)
- The Hydaspes (`hydaspes`)
- The Hot Dish (`hotdish`)
- From the Edge (`pataliputra`)
- Kalinga (`kalinga`)
- The Kings of the Forest (`forestkings`)
- Kanchi (`kanchi`)
- The Uncle (`uncle`)
- The Narmada (`narmada`)
- Vatapi (`vatapi`)
- Second Tarain (`tarain2`)
- The First Siege (`ranthambore`)
- The Stone (`stone`)
- The Last Gate (`lastgate`)
- Khatoli (`khatoli`)
- Dholpur (`dholpur`)
- Gagron (`gagron`)
- Bayana (`bayana`)
- Baz Bahadur (`bazbahadur`)
- Narrai (`narrai`)
- The Second Day (`narrai2`)
- Gogunda (`gogunda`)
- Dewair (`dewair`)
- Purandar (`purandar`)
- Pratapgad (`pratapgad`)
- Kolhapur (`kolhapur`)
- Out of Panhala (`panhala`)
- The Pass (`pavankhind`)
- A Night in Pune (`pune`)
- Purandar Again (`purandar1665`)
- Sinhagad (`sinhagad`)
- Sixty Men (`panhala1673`)
- Vellore (`vellore`)
- The Last Ride (`lastride`)
- The Ring Around the Ring (`jaitpur`)
- Bhopal (`bhopal`)
- Sonpet (`sonpet`)
- Ranthambore: The Guns of Ran (`ranthambore_akbar`)

**Hard 0 or 1 of 6, unfair** (0)
- none

**Doing nothing wins** (6)
- The Hydaspes (`hydaspes`): easy
- The Narmada (`narmada`): easy
- Khatoli (`khatoli`): easy, hard
- The Second Day (`narrai2`): easy
- Kolhapur (`kolhapur`): easy
- The Pass (`pavankhind`): easy

**Games of the good plan without an end** (counted as not won)
- none

## The table

Easy, Standard, Hard: games won of 6.

| Battle | Plan | Easy | Standard | Hard | Minutes E / S / H | Doing nothing E / S / H | Marks |
|---|---|---|---|---|---|---|---|
| **King Porus** | | | | | | | |
| The Hydaspes (`hydaspes`) | smart | 6 | 6 | 6 | 11.0 / 11.2 / 11.2 | **won** / lost / lost | **Hard too easy**, **Nothing wins** |
| **Samrat Chandragupta Maurya** | | | | | | | |
| The Hot Dish (`hotdish`) | three | 6 | 6 | 6 | 4.2 / 4.7 / 5.2 | lost / lost / lost | **Hard too easy** |
| From the Edge (`pataliputra`) | edge | 6 | 5 | 6 | 5.8 / 11.6 / 14.3 | lost / lost / lost | **Hard too easy** |
| Five Hundred Elephants (`seleucus`) | show | 6 | 6 | 3 | 10.6 / 10.5 / 9.8 | lost / lost / lost |  |
| **Samrat Ashoka** | | | | | | | |
| Kalinga (`kalinga`) | smart | 6 | 6 | 6 | 22.2 / 22.4 / 22.1 | lost / lost / lost | **Hard too easy** |
| **Samrat Samudragupta** | | | | | | | |
| Three Kings (`threekings`) | meet | 6 | 6 | 5 | 3.8 / 3.9 / 4.0 | lost / lost / lost |  |
| The Kings of the Forest (`forestkings`) | paths | 6 | 6 | 6 | 3.5 / 3.9 / 4.2 | lost / lost / lost | **Hard too easy** |
| Kanchi (`kanchi`) | mercy | 6 | 6 | 6 | 3.0 / 3.4 / 4.1 | lost / lost / lost | **Hard too easy** |
| **Pulakeshin II** | | | | | | | |
| The Uncle (`uncle`) | feed | 6 | 6 | 6 | 6.2 / 6.1 / 6.1 | lost / lost / lost | **Hard too easy** |
| Puri of the Western Sea (`puri`) | ebb | 6 | 6 | 4 | 2.4 / 3.4 / 4.1 | lost / lost / lost |  |
| The Narmada (`narmada`) | watch | 6 | 6 | 6 | 6.6 / 7.1 / 7.2 | **won** / lost / lost | **Hard too easy**, **Nothing wins** |
| Vatapi (`vatapi`) | hold | 6 | 6 | 6 | 6.4 / 6.5 / 6.5 | lost / lost / lost | **Hard too easy** |
| **Rani Naiki Devi** | | | | | | | |
| Kasahrada (`kasahrada`) | river | 6 | 5 | 5 | 4.0 / 4.0 / 4.2 | lost / lost / lost |  |
| **Prithviraj Chauhan** | | | | | | | |
| The Cousin (`gudapura`) | trust | 6 | 3 | 5 | 6.2 / 8.5 / 7.2 | lost / lost / lost | **Standard under 5** |
| Mahoba (`mahoba`) | plan | 6 | 4 | 2 | 6.2 / 7.8 / 6.2 | lost / lost / lost | **Standard under 5** |
| First Tarain (`tarain`) | wings | 6 | 5 | 3 | 2.3 / 2.7 / 2.6 | lost / lost / lost |  |
| Second Tarain (`tarain2`) | hold | 6 | 6 | 6 | 7.7 / 7.7 / 7.8 | lost / lost / lost | **Hard too easy** |
| **Hammir Dev Chauhan** | | | | | | | |
| The First Siege (`ranthambore`) | sally | 6 | 6 | 6 | 4.5 / 4.5 / 4.6 | lost / lost / lost | **Hard too easy** |
| The Guests (`hinduvat`) | height | 6 | 6 | 5 | 3.6 / 3.9 / 4.2 | lost / lost / lost |  |
| The Stone (`stone`) | lead | 6 | 6 | 6 | 3.2 / 3.6 / 3.3 | lost / lost / lost | **Hard too easy** |
| The Last Gate (`lastgate`) | hold | 6 | 6 | 6 | 7.0 / 7.3 / 6.3 | lost / lost / lost | **Hard too easy** |
| **Emperor Krishnadevaraya** | | | | | | | |
| The First Year (`diwani`) | posts | 6 | 6 | 4 | 6.6 / 7.9 / 8.2 | lost / lost / lost |  |
| The Road Up the Rock (`udayagiri`) | road | 6 | 5 | 3 | 6.0 / 8.1 / 8.1 | lost / lost / lost |  |
| The Eastern Gate (`kondavidu`) | door | 6 | 4 | 3 | 6.4 / 8.2 / 7.8 | lost / lost / lost | **Standard under 5** |
| Raichur (`raichur`) | bait | 6 | 6 | 2 | 3.6 / 4.3 / 4.3 | lost / lost / lost |  |
| **Maharana Sanga** | | | | | | | |
| Khatoli (`khatoli`) | line | 6 | 6 | 6 | 3.3 / 3.5 / 3.5 | **won** / lost / **won** | **Hard too easy**, **Nothing wins** |
| Dholpur (`dholpur`) | quick | 6 | 6 | 6 | 1.6 / 1.8 / 1.9 | lost / lost / lost | **Hard too easy** |
| Gagron (`gagron`) | yield | 6 | 6 | 6 | 1.2 / 1.3 / 1.4 | lost / lost / lost | **Hard too easy** |
| Bayana (`bayana`) | roads | 6 | 6 | 6 | 5.0 / 5.0 / 5.1 | no end / lost / lost | **Hard too easy** |
| Khanwa (`khanwa`) | wing | 6 | 5 | 4 | 1.3 / 1.6 / 1.8 | lost / lost / lost |  |
| **Rani Durgavati** | | | | | | | |
| Baz Bahadur (`bazbahadur`) | tour | 6 | 6 | 6 | 6.2 / 6.3 / 6.2 | lost / lost / lost | **Hard too easy** |
| Narrai (`narrai`) | lead | 6 | 5 | 6 | 3.9 / 4.0 / 4.0 | lost / lost / lost | **Hard too easy** |
| The Second Day (`narrai2`) | night | 6 | 6 | 6 | 3.6 / 3.6 / 3.7 | **won** / lost / lost | **Hard too easy**, **Nothing wins** |
| **Maharana Pratap** | | | | | | | |
| Chittor (`chittor`) | hold | 6 | 5 | 3 | 10.3 / 10.3 / 10.2 | lost / lost / lost |  |
| Haldighati (`haldighati`) | field | 6 | 6 | 4 | 5.7 / 5.9 / 6.0 | lost / lost / lost |  |
| Gogunda (`gogunda`) | roads | 6 | 6 | 6 | 7.5 / 8.6 / 8.8 | lost / lost / lost | **Hard too easy** |
| Mohi (`mohi`) | wait | 6 | 6 | 5 | 6.2 / 6.3 / 6.3 | lost / lost / lost |  |
| Kumbhalgarh (`kumbhalgarh`) | wait | 6 | 6 | 3 | 8.5 / 8.6 / 8.1 | lost / lost / lost |  |
| Dewair (`dewair`) | fires | 6 | 6 | 6 | 5.6 / 5.8 / 5.9 | no end / no end / no end | **Hard too easy** |
| The Last Hunt (`lasthunt`) | move | 6 | 6 | 3 | 6.5 / 6.8 / 5.8 | lost / lost / lost |  |
| **Chhatrapati Shivaji Maharaj** | | | | | | | |
| Purandar (`purandar`) | stones | 6 | 6 | 6 | 3.7 / 4.0 / 4.2 | no end / lost / lost | **Hard too easy** |
| Pratapgad (`pratapgad`) | sides | 6 | 6 | 6 | 3.2 / 3.4 / 3.4 | lost / lost / lost | **Hard too easy** |
| Kolhapur (`kolhapur`) | wings | 6 | 6 | 6 | 3.7 / 3.9 / 3.8 | **won** / lost / lost | **Hard too easy**, **Nothing wins** |
| Out of Panhala (`panhala`) | two | 6 | 6 | 6 | 2.0 / 2.1 / 2.0 | lost / lost / lost | **Hard too easy** |
| The Pass (`pavankhind`) | turns | 6 | 6 | 6 | 5.1 / 5.1 / 5.1 | **won** / lost / lost | **Hard too easy**, **Nothing wins** |
| Chakan (`chakan`) | ears | 6 | 5 | 5 | 8.0 / 8.0 / 8.0 | lost / lost / lost |  |
| Umberkhind (`umberkhind`) | trap | 6 | 6 | 5 | 2.1 / 2.6 / 3.4 | lost / lost / lost |  |
| A Night in Pune (`pune`) | quiet | 6 | 6 | 6 | 3.4 / 3.2 / 3.2 | lost / lost / lost | **Hard too easy** |
| Purandar Again (`purandar1665`) | once | 6 | 6 | 6 | 9.0 / 9.0 / 9.0 | lost / lost / lost | **Hard too easy** |
| Sinhagad (`sinhagad`) | gate | 6 | 6 | 6 | 2.8 / 3.0 / 3.1 | lost / lost / lost | **Hard too easy** |
| The Road from Surat (`dindori`) | three | 6 | 6 | 4 | 8.0 / 8.4 / 8.3 | lost / lost / lost |  |
| Salher (`salher`) | lure | 6 | 6 | 3 | 7.0 / 7.3 / 7.5 | lost / lost / lost |  |
| Sixty Men (`panhala1673`) | sound | 6 | 6 | 6 | 3.6 / 5.3 / 6.1 | lost / lost / lost | **Hard too easy** |
| The Lake and the Seven (`umrani`) | truce | 6 | 5 | 3 | 9.7 / 9.7 / 9.5 | lost / lost / lost |  |
| Ponda (`ponda`) | both | 6 | 6 | 2 | 10.3 / 10.4 / 10.3 | lost / lost / lost |  |
| Vellore (`vellore`) | two | 6 | 6 | 6 | 9.9 / 9.9 / 10.0 | lost / lost / lost | **Hard too easy** |
| The Last Ride (`lastride`) | lure | 6 | 6 | 6 | 6.4 / 6.8 / 6.7 | lost / lost / lost | **Hard too easy** |
| **Peshwa Bajirao** | | | | | | | |
| Palkhed (`palkhed`) | ring | 6 | 5 | 4 | 4.4 / 4.4 / 4.4 | lost / lost / lost |  |
| The Ring Around the Ring (`jaitpur`) | choose | 6 | 4 | 6 | 3.9 / 4.1 / 4.3 | lost / lost / lost | **Standard under 5**, **Hard too easy** |
| Before Delhi (`delhi`) | turn | 6 | 5 | 4 | 3.9 / 4.2 / 4.2 | lost / lost / lost |  |
| Bhopal (`bhopal`) | starve | 6 | 6 | 6 | 4.0 / 4.0 / 4.2 | lost / lost / lost | **Hard too easy** |
| **Sultana Chand Bibi** | | | | | | | |
| The Gap in the Wall (`ahmednagar`) | gap | 6 | 6 | 5 | 3.2 / 3.6 / 3.8 | lost / lost / lost |  |
| Sonpet (`sonpet`) | gather | 6 | 6 | 6 | 5.0 / 5.1 / 5.3 | lost / lost / lost | **Hard too easy** |
| **Padshah Akbar** | | | | | | | |
| Panipat: The Vanguard (`panipat_vanguard`) | round | 6 | 6 | 5 | 4.1 / 4.3 / 4.2 | lost / lost / lost |  |
| Ranthambore: The Guns of Ran (`ranthambore_akbar`) | road | 6 | 6 | 6 | 4.2 / 4.8 / 5.1 | lost / lost / lost | **Hard too easy** |
| The Ride to Gujarat (`ahmedabad_akbar`) | sweep | 6 | 6 | 5 | 4.0 / 4.0 / 4.1 | lost / lost / lost |  |
| Haldighati: Man Singh (`haldighati_amber`) | plain | 6 | 6 | 5 | 4.3 / 4.6 / 4.4 | lost / lost / lost |  |
| Gogunda: The Hungry Winner (`gogunda_amber`) | guard | 6 | 6 | 5 | 4.3 / 4.3 / 4.2 | lost / lost / lost |  |
| Ahmadnagar: Prince Murad (`ahmednagar_murad`) | strike | 6 | 6 | 4 | 3.3 / 4.0 / 4.1 | lost / lost / lost |  |
