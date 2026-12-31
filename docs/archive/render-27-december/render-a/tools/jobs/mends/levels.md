# levels.patch: Medium and Hard of Single Player (js/rivals.js, js/ai.js)

Apply after build-lachit's rivals_3.patch (md5 9b7f10b6). Applies on Version 75 (29ea2905). Easy is unchanged, and so are the battles.

Measured on 33ec1575 + rivals_3 + feel_10, 11, 15 (practice players of tools/tests/single.mjs, limit 200, 188 map, 60 minutes).

| | before | after | wanted |
|---|---|---|---|
| Medium, newcomer wins | 20 of 20 | 41 of 60 (2 lost, 17 open), usual win minute 37 | 7 to 8 of 10 |
| Medium, ordinary wins | 10 of 10 | 8 of 10 (none lost, 2 open) | about 9 of 10 |
| Medium, nobody gives orders | 2 of 5 never finished | 5 of 5 lost between minute 22 and 24 | lost by 25 to 45 |
| Medium, first blow earliest | 8.9 | 8.7 | not before 7 |
| Hard, ordinary wins | 0 of 21 (on a65a7d3-era code, without rivals_3) | 7 of 20 (9 lost, 4 open) | 3 to 4 of 10 |
| Hard, good wins | not measured | 9 of 10 (1 open) | 8 to 9 of 10 |
| Hard, nobody gives orders | lost | 5 of 5 lost by minute 15 | - |

Hard, ordinary, per rival (of 4): even 1, raider 1, builder 1, elephant 3, horse 1.

Medium newcomer, wins of three seeds:

| | mewar | punjab | godavari | kaveri |
|---|---|---|---|---|
| even | 3 | 2 | 3 | 3 |
| raider | 3 | 2 | 3 | 3 |
| builder | 1 | 2 | 2 | 1 |
| horse | 1 | 1 | 3 | 3 |
| elephant | 1 | 0 | 3 | 1 |

Short of what was asked: the newcomer is a little under 7 of 10, the elephant lord on punjab beat him 3 times of 3 (or ran past the hour), and 17 of 60 matches are still open after an hour.

