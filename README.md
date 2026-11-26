# The World in One Day — 25 November 2026

[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/c/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/freezzard/news25-entry2/rank.svg)](https://make.fun/c/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/freezzard/news25-entry2/reward.svg)](https://make.fun/c/news-image-20261125)

One image that sums up the world's news of Wednesday 25 November 2026:
a dense broadsheet digest — 3 hero stories with tall illustrated scenes,
a pinned world map with region and subject tallies, 12 illustrated cards,
a day-in-numbers strip, and 24 numbered briefs. 39 stories in all: 9 from
Africa, 8 from the Americas, and a footer that states the date check —
every story dated 25 November 2026 (UTC).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

The program copies `entry.png` to `/output/entry.png` (or
`$MAKEFUN_OUTPUT_DIR/entry.png`) after verifying it byte by byte: PNG
signature, 1024x1024 IHDR, 8-bit RGB/RGBA, every chunk CRC, an IDAT chunk,
and the 1 MiB cap. It runs twice with identical bytes and uses no network.

`build_paint.py` is the painter that drew `entry.png` (Pillow, deterministic).
It is kept in the repository so the image can be rebuilt and inspected.

## The day in the image

- **Heroes:** Wall Street erases a 1,100-point intraday plunge (Dow
  +0.33% to 50,183; Nasdaq −0.62%; Nvidia −3.9%) · Pakistan's first
  astronaut lifts off aboard Shenzhou-24 · Kyiv claims a drone strike on
  a Russian cargo ship in the Gulf of Finland.
- **Cards:** the Houthi strike on Riyadh's tallest tower, Iran's blockade
  vow and the Hormuz tanker mines, the Cairo tanker fire (31 killed), the
  Blue Nile drone strikes (19 killed), Sarkozy's trial, Abrego Garcia's
  departure for Spain, Giuliani's Medal of Freedom, the CIA/ODNI breach,
  Huawei's US verdict, the Eskisehir helicopter crash, Kenya's eCitizen
  breach, Spain's 20 weeks' leave.
- **Briefs:** the Bayelsa boat capsize, Pete Edochie's death, the Africa
  CDC board deferral, the Villavicencio car bomb, the Trump tariff plan,
  Gaza's meningitis outbreak, Nepal's quake, the Rohingya returns, and more.
