---
name: north-pole-shot
description: Create, revise or review North Pole Express animation and sound. Use for window shots, Pip and wildlife performances, train ambience, loop edits and picture-to-sound timing in this project.
---

# North Pole Express animation and sound

Start with the [production defaults](../../../North%20Pole%20Express.md#start-here-before-making-a-shot) and the closest successful example. Identify the change being tested and what should stay the same. For a review, inspect the existing file first. Run project commands from the folder containing [README.md](../../../README.md).

## Picture

- For a scene on the route, locate it in [the night run](../../../North%20Pole%20Express.md#the-night-run). Check the viewing side in [the route study](../../../route/index.html). For Pip, check the hat against [his five visits](../../../North%20Pole%20Express.md#pips-five-visits).
- For framing or materials, compare a still against the chosen reference. For travel, judge a moving clip in the window. When scenery appears to slide, check the route, depth and camera positions together before adjusting blur.
- For character acting, compare the [raw take](../../../motion/wan/) with the same gesture in the composite. A good take can supply movement even if its outlines change. Use the [animation notes](../../../docs/animation.md) for timing and posing. Keep the mitten target and the calf’s nose on the same timeline when retiming either character.
- For a new performance, check [shot settings](../../../motion/source/shots.json) and [cache and rebuild instructions](../../../North%20Pole%20Express.md#how-to-reuse-a-performance) before running inference. Reuse the selected layer for a timing or scenery test where possible. The [pricing notes](../../../docs/model-pricing.md) are estimates. Use paid services only within the user’s authorization.

## Sound

- Use the [sound notes](../../../sound/Source.md) to choose the opening or steady ride and to rebuild the mix. Keep the source and credit together. For timing a recording, use the [conductor cues](../../../North%20Pole%20Express.md#the-conductor). Leave voices out of routine motion tests.
- For a loop, check the end joined directly to the beginning, then check it again after encoding. Listen for a double wheel strike, a level change or a gap. For a cue, compare its time with the intended action in the final file. At 48 fps and 48 kHz, each frame spans 1,000 audio samples.
- The [window renderer](../../../motion/source/window_seat.py) usually takes its soundtrack from `sound/travel.mp3` starting at 28 seconds. B19 starts at 13 seconds and adds [skybound.py](../../../motion/source/skybound.py) cues. B20 uses the [quiet minute mix](../../../sound/source/quiet.py) and [winter_line.py](../../../motion/source/winter_line.py). For the [B24 ride](../../../North%20Pole%20Express.md#b24--nervatnet), use the continuous recording and add the close latch after calculating motion. For sound-only changes, reuse the picture and check the revised mix in the encoded file.

## Review

Use a fresh output path. For a quick 360p pose check, add `--width 640 --inspect 10.5 13 13.3 14.15` to the B17 render command in the [test notes](../../../North%20Pole%20Express.md#test-notes-for-production). This produces a silent sequence of selected frames. For pacing or sync, play a continuous excerpt at normal speed.

After changing frost movement, run `python -m unittest discover -s motion/source` to check legs, planted hooves and contact. Check the rendered gesture as well. State which checks you performed and flag anything you could not see or hear.

Give the user the file path and useful review times. Keep temporary checks separate from the requested output. Record decisions in the production guide once reviewed.
