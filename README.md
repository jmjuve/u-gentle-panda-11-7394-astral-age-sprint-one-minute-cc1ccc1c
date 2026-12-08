# Astral Age Sprint: One Minute of Star Magic

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/jmjuve/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/jmjuve/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 40-second vertical pilot for an 80s New Age space magic fantasy
series: nebula skies, chrome geometry, glowing sigils, synth pads,
and a hooded traveller who turns up in the first shot and is
remembered by the last — for the
[make.fun bounty](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c).

## Entry

`video.mp4` — 40 seconds, 1080x1920, H.264 + AAC. Eight shots of
five seconds: the traveller under the synthwave sun and its sigil,
the portal arch, floating chrome geometry, the sigil close-up, a
starfield warp, the chrome bridge, the crystal obelisk, and the
bookend return. `keyframes.jpg` is the 8-still sheet the judge sees,
made from the video with the kit's exact commands.

## How it works

`make_video.py` (run on the builder's machine) draws every frame
with PIL — original characters, visuals and sound, nothing borrowed —
assembles the video with ffmpeg, and writes `keyframes.jpg`.
`main.py` (standard library only, the program make.fun runs) copies
`keyframes.jpg` to `/output/entry.png` and prints that path. Run the
build with:

```sh
python3 make_video.py
python3 main.py
```
