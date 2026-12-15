# Sound studies for North Pole Express

Both one-minute sketches leave room for a new performance. They contain no conductor, score or added passenger voices.

- [Opening rehearsal](opening.mp3) starts with a carriage at rest, footsteps, a door and the first wheel pairs. The three speaking cues are at 4, 20 and 38 seconds. The ticket punch lands just before the third cue. Two light taps on the glass suggest Pip at the window.
- [Inside the carriage](travel.mp3) has a steady rolling rhythm for comparing stills. The end overlaps the beginning for repeat playback.

## Skybound

[B19](../motion/B19-skybound.mp4) uses seconds 13–43 of [the steady ride](travel.mp3). The [local stereo mix](../motion/source/skybound.py) adds carriage knocks, two taps at 6.58 and 6.89 seconds, frost, hoof contacts and a chime when the calf touches Pip’s hand. There are no added voices or music.

## The quiet minute

For [B20](../motion/B20-the-quiet-minute.mp4), [quiet.py](source/quiet.py) rebuilds the uncompressed steady ride from the field recording below. It follows six wheel strikes in the recording to time the woodwork, latch and a small ceramic clink. The side reflections soften over open water. The bridge carries a separate line across the inlet, so there is no sound of our carriage crossing it.

The 48 kHz stereo mix fades in over 0.36 seconds and out over 0.8 seconds. These fades are for the standalone review. Keep the continuous train bed under the joins when cutting a longer stretch. There is no music or dialogue.

The [B23 latch test](../North%20Pole%20Express.md#b23--the-brass-latch) adds an original synthesized brass rattle to this mix. It uses the same field recording and credit.

### B24 at Nervatnet

The [90-second ride](../North%20Pole%20Express.md#b24--nervatnet) uses one continuous stretch of the wheel recording. The overlapping end of the one-minute sketch is disabled. The mix opens up a second time as the lantern landing comes into view. Eight wheel events drive the carriage. Only the strike at 15.945 s moves the latch. The three brass contacts follow at 15.976, 16.030 and 16.066 s. The joint under the herd stays quiet at the window.

[The renderer](../motion/source/onward.py) calls `quiet.render(path, onward=True)` for the wheel track, calculates the carriage motion and then adds [the brass](source/latch.py). Keep that order for remixes. Both ends of this review fade once. There is no fade at the one-minute mark.

The encoded review measures −25.3 LUFS integrated and −9.5 dBTP. The latch peaks in the picture at 15.958 s and touches down audibly one frame later. Ten checks against the stereo master, including the crossing at 60 s, found no sample offset.

### B25 · The paper stars

The [ten-minute journey](../North%20Pole%20Express.md#b25--the-paper-stars) uses the same wheel recording. [Passage](source/passage.py) joins three passes at 3:50.76 and 7:02.02. Each edit overlaps two matched groups of wheel beats. The local spacing of the beats also sets the camera speed. The tunnel walls, bridge decks and open water share their cue times with the picture.

Forty wheel impacts drive the suspension. Four lift the brass catch, near 0:16, 2:46, 6:20 and 9:11. Keep the [close brass](source/latch.py) out of the suspension input. The [picture renderer](../motion/source/through.py) calls the mix once and adds those contacts after calculating the movement. That keeps the latch from shaking the whole carriage a second time.

The paper stars have no sound of their own. Leave the conductor, children and music out of this stretch. Keep the source credit below with the exported film.

The encoded review measures −25.3 LUFS integrated, 1.0 LU of loudness range and −9.3 dBTP. Both channels lined up with the 48 kHz master at all 36 sampled times, including the two edits. The first brass contact in each group follows the peak of the visible lift by 8–21 ms. All twelve taps survived the AAC encode.

For a sound-only revision that keeps the wheel and latch timing, supply a complete stereo mix of 28,800,000 samples per channel at 48 kHz. From the project root, copy the existing picture and credits into a fresh review file.

```sh
ffmpeg -n -i motion/B25-the-paper-stars.mp4 -i revised-mix.wav -map 0:v:0 -map 1:a:0 -map_metadata 0 -c:v copy -c:a aac -b:a 256k -movflags +faststart B25-remix-review.mp4
```

### B26 · Around the bend

[Around the bend](../North%20Pole%20Express.md#b26--around-the-bend) keeps the B25 wheel bed, room changes and four latch movements. Pass the same recording to the suspension first. The gentle rocking between impacts needs no extra rattle.

At the two glimpses of our engine, the [locomotive](../motion/source/engine.py) supplies the driver rotation and distance to the seat. [Passage](source/passage.py) shapes filtered noise into four soft exhaust beats per revolution. The delay across the valley changes by distance, roughly half a second. The first sound falls away as the engine enters the hillside. A low resonance follows our own wheels across the timber deck from 4:14 to 4:33. On the coast, the sound fades when our carriage goes under cover. All three changes are mixed after the suspension and close brass.

The encoded ride measures −25.3 LUFS integrated and −9.3 dBTP. Both channels matched the stereo master with zero sample offset at 44 points, including the edits and the four rattles. All twelve individual brass contacts survived encoding.

### B27 · Across the sound

[Across the sound](../North%20Pole%20Express.md#b27--across-the-sound) uses the original B25 wheel mix to drive the seat and curtains. [The renderer](../motion/source/through.py) uses the same underlying recording for the listener, with the coastal crossing starting at 7:26.87 and the short tunnel moved to 7:59.5–8:03.1. Keep the original impacts and the four small latch rattles.

Both glimpses of the engine use the [same track as the seat](../motion/source/alignment.py). The exhaust follows the wheel turns and falls away when the chimney enters each tunnel. Allow about 0.65–0.76 seconds for the sound to reach us. The wooden deck resonates under our carriage from about 4:08 to 4:33.

The encoded B27 mix measures −25.3 LUFS integrated and −9.3 dBTP. Both channels aligned with the master to the sample at 63 points, including the moved portal and the return to the forest. All twelve brass contacts survived the AAC encode. These are signal checks. A listening pass on speakers is still useful.

## Field recording

Ural-66 recorded [Стук колёс поезда (Knocking wheels of train)](https://commons.wikimedia.org/wiki/File:Стук_колёс_поезда.ogg) in a railway carriage on 13 November 2014. Wikimedia Commons lists the recording under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The source file was retrieved on 14 December 2026 UTC. Its SHA-256 digest is `3319448a22e30ee1ca36a4c5ef98e14e062077b1c985ce166e80ebf6a0df30b5`.

The opening uses a section starting around 2 minutes 27 seconds. The steady ride uses a section starting around 7 seconds. The sketches vary playback speed, soften sustained midrange noise, add short interior reflections, reinforce wheel impacts and mix in original synthesized room sound and effects. The downloadable MP3 files are 48 kHz stereo at 192 kbps.

Suggested credit for a cut using this recording

> Train wheels recorded by Ural-66, via Wikimedia Commons (CC0 1.0). Edited and mixed for North Pole Express.

## Rebuilding the sound

The project includes the [source recording](source/rail.ogg), [mix script](source/mix.py) and [Python dependencies](source/requirements.txt). The script renders both tracks in a fixed order with a fixed random seed. From the project folder with these packages installed, run `python3 sound/source/mix.py output` to make the two stereo 24-bit WAV files in the output directory. The rehearsal cues are in the separate [conductor script](../Conductor.pdf).
