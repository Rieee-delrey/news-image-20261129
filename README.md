# news-image-20261129

Sum up 29 November 2026's world news in one image — a make.fun entry.

![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)
![rank](https://make.fun/badge/news-image-20261129/Rieee-delrey/news-image-20261129/rank.svg)
![reward](https://make.fun/badge/news-image-20261129/Rieee-delrey/news-image-20261129/reward.svg)

## The image

A dense 1024x1024 newspaper front page for **Sunday 29 November 2026**,
drawn by `main.py` (Python standard library only: own 5x7 bitmap font,
own shape drawing, own PNG writer). No network, runs twice byte-identical.

- **Hero: Spain votes today** — snap general election, polls 09:00-20:00 CET,
  38.6m voters, 350 seats, PP leading the polls, Vox able to enter national
  government for the first time since Franco.
- **Panels:** Davis Cup final (Italy v Spain, Bologna), first Sunday of
  Advent (new liturgical year, theme Hope), Qatar Grand Prix (Russell on
  pole, Lusail), Spain: the stakes (PP v PSOE, housing and immigration,
  PP + Vox above 176 seats in the polls), the Los Angeles 5.0 earthquake,
  and sport Sunday (Australian PGA final round, Dubai 7s finals). Chess
  World Championship game 5 (Gukesh v Sindarov, Geneva, 2-2) is in the
  brief and the day-ahead timeline.
- **World map** with 7 numbered dots, a UTC timeline of the day ahead, and
  a 20-item World in Brief.
- **Date check on the page:** every story happened or was first reported on
  29 November 2026; `*` marks items decided Sat 28 Nov and first carried in
  the overnight wires dated 29 Nov UTC.

## Run

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, under 1 MiB, byte-identical across runs).
