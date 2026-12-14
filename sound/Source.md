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

## Field recording

Ural-66 recorded [Стук колёс поезда (Knocking wheels of train)](https://commons.wikimedia.org/wiki/File:Стук_колёс_поезда.ogg) in a railway carriage on 13 November 2014. Wikimedia Commons lists the recording under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The source file was retrieved on 14 December 2026 UTC. Its SHA-256 digest is `3319448a22e30ee1ca36a4c5ef98e14e062077b1c985ce166e80ebf6a0df30b5`.

The opening uses a section starting around 2 minutes 27 seconds. The steady ride uses a section starting around 7 seconds. The sketches vary playback speed, soften sustained midrange noise, add short interior reflections, reinforce wheel impacts and mix in original synthesized room sound and effects. The downloadable MP3 files are 48 kHz stereo at 192 kbps.

Suggested credit for a cut using this recording

> Train wheels recorded by Ural-66, via Wikimedia Commons (CC0 1.0). Edited and mixed for North Pole Express.

## Rebuilding the sound

The project includes the [source recording](source/rail.ogg), [mix script](source/mix.py) and [Python dependencies](source/requirements.txt). The script renders both tracks in a fixed order with a fixed random seed. From the project folder with these packages installed, run `python3 sound/source/mix.py output` to make the two stereo 24-bit WAV files in the output directory. The rehearsal cues are in the separate [conductor script](../Conductor.pdf).
