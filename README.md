# The World Today — Sunday 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Rieee-delrey/news-image-20261129/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Rieee-delrey/news-image-20261129/reward.svg)](https://make.fun/c/news-image-20261129)

A one-page newspaper front page summing up the world's news of Sunday
29 November 2026, drawn by `main.py` (Python 3.13, standard library
only, no network, no external assets). The program writes
`out/entry.png`: a 1024x1024 PNG, deterministic across runs.

## The day, concluded

- **Spain decides.** The PP wins the most seats in the snap general
  election: PP 133, PSOE 115, Vox 48 on the provisional count (26%
  counted), PP + Vox 181 seats, above the 176 needed for a majority.
  Feijoo is set to become prime minister; Sanchez's eight years end;
  Vox enters national government for the first time since Franco.
  Turnout 69.9%.
- **Davis Cup.** Spain beat Italy 2-1 in Bologna: Musetti d. Jodar
  6-7(4) 6-2 6-1, Alcaraz d. Cobolli 6-2 7-6(4), Granollers/Martinez
  take the deciding doubles. Spain's 7th title, first since 2019;
  Italy denied a 4th straight title.
- **Qatar GP.** Antonelli (Mercedes) wins, his 10th win of the season;
  Russell 2nd (+31.476s) after debris damage in his pit stop; Piastri
  3rd, Verstappen 4th; Ferrari 2nd in the constructors' standings.
- **Chess, Game 5.** Sindarov beats Gukesh 1-0 in Geneva (47 moves;
  Gukesh blunder 31...Qd2) and leads the 14-game world championship
  match 3-2, the first decisive game after four draws.
- **Aus PGA.** Von Dellingshausen wins at -16 (final round 72 after a
  lightning delay), two shots clear of Hojgaard, Barron and
  Aphibarnrat (-14); earns a US PGA Championship invite.
- **Dubai 7s.** Fiji beat Argentina 21-14 in the men's final; New
  Zealand beat Japan 27-0 in the women's, after Japan stunned world
  champions Australia 24-14 in the semi.
- **Pakistan to Saudi Arabia.** Pakistan will send troops to bolster
  Saudi defences as Houthi attacks intensify, the first deployment
  under the August joint defence pact; no numbers disclosed.
- **Swiss vote.** Voters back easing arms exports 54.3% to 36 partner
  states; Ukraine stays barred. Fireworks curbed, a VAT rise for
  pensions rejected.
- **Israel.** Netanyahu-Eisenkot unity talks collapse after two hours
  with no deal; Eisenkot will try to form a government without Likud.
- Also: Kamchatka M6.7 quake, the LA 5.0 quake*, El Nino floods still
  covering Piura, US weather alerts over 63M people on Thanksgiving
  travel Sunday, and the First Sunday of Advent.

Every story happened or was first reported on 29 November 2026.
\* marks the LA quake, decided Sat 28 Nov and first carried in
overnight wires dated 29 Nov UTC.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs write byte-identical output. The image is drawn with an own
5x7 bitmap font, own shape drawing and own PNG writer; nothing is
downloaded or read from outside the repository.

## Licence

MIT — see LICENSE.
