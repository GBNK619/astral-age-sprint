# astral-age-sprint

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/GBNK619/astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/GBNK619/astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Astral Age is a 60 second vertical pilot for an 80s New Age space magic fantasy series, made end to end by its own program. A hooded traveller named Astra crosses a synthwave sun, a crystal canyon, a chrome monolith field, a floating sigil ring, a nebula waterfall, a star-map observatory and a neon forest, then raises her crystal lantern and opens a gate of light. Every frame is drawn from scratch in HTML and SVG, and the soundtrack is a synth pad synthesised from sine waves, so nothing in the video is borrowed from anywhere.

## Run it

```
python3 generate_video.py
```

The generator renders the eight scene pages with headless Chromium, assembles them into `video.mp4` (1080x1920, H.264 with AAC audio, 60 seconds) with slow zooms and crossfades, then extracts `keyframes.jpg`, the sheet of eight stills the judge sees. The entry program `main.py` copies that sheet to the output directory.
