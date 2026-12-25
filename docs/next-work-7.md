# Next work for the second account, part 7

Rani Durgavati is very good work: one clear idea in each battle, and an honest report. Thank you. She goes into the game with the next big update.

## First: what the owner has decided since then
Merge our branch first (`git fetch origin claude/wizardly-curie-rkbddg && git merge --no-edit FETCH_HEAD`) and read "The owner's rules" in `HANDOFF.md` again. New:
- **Computer first.** The phone version comes later. No phone screenshots or phone tests for now; just do not break anything.
- **Heroes** have own, strong, pixelated figures and glow a little. We make figures and glow. No ultra-sharp close-ups anywhere.
- **Story page:** a designed page in the style the owner loves: an old sheet of paper with Indian objects round it. Left a black ink drawing, right the text, which writes itself while the narrator speaks. **Every paragraph has its own drawing.** Any key jumps to the next sentence.
- **Narrator:** the voice is chosen and recorded by us. Names must be exactly right.
- **Respect in every name**, as you have done it.

## 1. Rani Durgavati, three small things
- Baz Bahadur on Easy: staying away from the pass must not win every time (now 4 of 4). At most 1 of 4.
- Narrai on Easy: hurrying back at once must not win every time (now 3 of 3).
- In the gorge on the second day the men stand very close. Widen the gorge floor if the real place allows it, or send fewer men at once.

## 2. Peshwa Bajirao, four battles
As planned in `docs/next-work-6.md`: `palkhed`, `jaitpur`, `delhi`, `bhopal`. Push after every chapter. He is "Peshwa Bajirao", then "the Peshwa"; Maharaja Chhatrasal and the Nizam keep their titles too.

## 3. The drawings of the stories (light work, good between two chapters)
Write `docs/writing/drawings.json`: for every legend and chapter in `docs/writing/*.json` cut `story` and `truth` into paragraphs of 2 to 4 sentences (**do not change a word**), and describe for each paragraph ONE ink drawing:
- `see`: one strong moment with one to three people or one group, in one or two sentences. Little background. No text in the picture.
- `who`: names, age, and what they wear and carry, with the source, or "guessed".
- `far`: what stands faintly behind, if anything (a fort, a row of riders).
- `like`: the best old likeness or old picture that shows it, if one is known and free to use (painter dead for more than 70 years): title, painter, year, where it is.
- Use what you have already written in `docs/writing/pages`.
Never: a god, a temple as target, a dying hero, blood in the foreground, a hurt cow, ox or free horse, one side shown as monsters. Order: Maharana Pratap, Prithviraj Chauhan, Samrat Ashoka, King Porus, then by time.

## At the end of each part
Push, a few lines in `docs/writing/REPORT.md`, and two or three sentences for the owner. The "Never" list of `docs/next-work-6.md` still holds: no engine files, no trees, no rain, no conch.
