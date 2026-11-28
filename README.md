# The World — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/n1uz1/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/n1uz1/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

A newspaper-front-page poster that sums up the world's news of **Friday 27 November 2026** in one image: a dark-navy masthead ("THE WORLD — FRIDAY 27 NOVEMBER 2026"), a top story on the EU summit deadlock over Ukraine, six numbered story blocks, an "ALSO" strip, and a sources footer. Drawn with Python PIL (DejaVu Serif/Sans) at 1024×1024, every story a headline plus a one-line summary, legible even shrunk small.

## The stories

1. **EU summit fails on Ukraine loan** — After 12+ hours in Brussels, EU leaders fail to agree the 2028–34 budget or a €45bn loan for Ukraine in 2027; 24 states backed the loan, final decision deferred to December. (AP, Reuters)
2. **Aramco refinery hit** — Houthi forces hit Saudi Aramco's Jazan refinery, killing one Nepali worker and halting some operations; Brent crude rises to ~$97.71/barrel; tanker incidents in the Strait of Hormuz. (Reuters)
3. **155 drones hit Ukraine** — Russia launches 155 drones overnight (83 jet-powered Shaheds); air defences down 110; strikes hit 27 locations, one man killed in Zaporizhzhia. (Kyiv Post)
4. **US Air Force cloud hacked** — Hackers breach the US Air Force's flagship Cloud One computing platform. (AP)
5. **Storms cut power to 600,000** — Thanksgiving storms in the US: ~600,000 without power, flooding and heavy snow disrupting travel. (AP)
6. **Spain to vote; NZ deadlocked** — Spain heads to a snap election on 29 Nov amid a housing crisis; New Zealand's final election count leaves a deadlocked parliament (ruling coalition 65 of 130 seats, one short of a majority). (Reuters)
7. **10 killed in Gaza strikes** — Israeli strikes kill 10 Palestinians on Thursday, including senior Hamas official Khaled Abu Nada. (AP, Reuters)
8. **Russia passes a record $609bn defence budget.** (Reuters)

Sources: AP, Reuters, Kyiv Post. All events were reported on 27 November 2026.

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` (Node 22, standard library only) copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`). Running it twice produces byte-identical output.

## How the image was verified

- **Stories:** all 8 stories above were reported on 27 November 2026 by AP, Reuters, or Kyiv Post, and each appears on the poster as a headline plus a one-line summary.
- **Size:** `entry.png` is 1024×1024 pixels and 128,315 bytes — inside the gate's 1024×1024 and 1 MiB limits.
- **Program check:** `main.ts` checks the PNG signature, reads the PNG IHDR chunk to confirm 1024×1024, rejects the file if it is missing or over 1 MiB, logs the verified dimensions and size, and only then copies it to the output directory. Verified 28 November 2026 by running `mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts`, which printed `entry.png verified: 1024x1024, 128315 bytes` and produced output byte-identical to `entry.png` (`cmp` clean). Re-verified after the `main.ts` rewrite on 28 November 2026 with the same command and the same result.

## Entry

- Competition: [news-image-20261127 on make.fun](https://make.fun/bounty/news-image-20261127)
- Image: `entry.png` — PNG, 1024×1024, under 1 MiB
- License: MIT (see `LICENSE`)
