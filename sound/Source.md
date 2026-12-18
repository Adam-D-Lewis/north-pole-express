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

### B28 · The Last Stop on the Map

[B28](../North%20Pole%20Express.md#b28--the-last-stop-on-the-map) uses 6:54–7:18 of B25’s continuous carriage recording and matching suspension. The distant engine follows its wheel turns and the sound takes time to reach the seat. Our own wheels keep their rhythm. The latch stays still.

[The glass sounds](../motion/source/crystals.py) come from B19. [The mix](../motion/source/last_stop.py) follows the flake from Pip’s mitten at frame 350 to the last pile at frame 504. Both are timed at 1,000 samples per frame. The step onto the frost is quieter than either strike. The encoded stereo mix measures −25.5 LUFS integrated and −9.8 dBTP. The five glass cues survived encoding, with zero sample offset from the master at all 49 stereo checks. Check their balance by ear at ordinary room volume.

### B29 · The Starlight Rails

[B29](../North%20Pole%20Express.md#b29--the-starlight-rails) changes the speed of the wheels at the source. The third take in [passage.py](source/passage.py) uses `BODO_RATES`. The recorded wheel period sets the speed of the train. The carriage, brass and curtains respond to this new recording before adding the distant exhaust and Pip’s glass sounds. The mitten release and the strike at the pier keep B28’s timing.

The wheel groups come about 1.48 seconds apart in the harbor and 1.01 seconds apart out on the water. The encoded mix measures −25.2 LUFS integrated and −10.7 dBTP. Both channels aligned with the master at all 49 checks, including the strike at frame 504. The listening pass covered the full clip in mono. Check stereo placement on speakers.

### B30 · Above the Clouds

[B30](../North%20Pole%20Express.md#b30--above-the-clouds) uses `ASCENT_RATES` and `OPEN_WATER` in [passage.py](source/passage.py). Keep the wheels continuous through the cloud. The measured spacing between groups of wheel strikes falls from 1.48 s in the harbor to 1.01 s off the pier and 0.82 s above the clouds.

After deriving the suspension, [follow the two sparks](../motion/source/last_stop.py) with quiet, panned glass sounds until they clear the curtain. Add the wooden deck under our own wheels from 0:33.57 to 0:43.59. Soften the high frequencies in the mist and bring them back as the boat appears below. The latch stays still.

The encoded mix measures −24.9 LUFS integrated and −9.4 dBTP. Both channels matched the master with zero sample offset at 168 positions. The listening check covered the full 80 seconds in mono. Check the stereo sweep on speakers.

### B32 · The Pom-Pom Thief

[Pip’s first visit](../North%20Pole%20Express.md#b32--the-pom-pom-thief) uses seconds 45–75 of B24’s continuous carriage recording. Calculate the suspension first and add the close latch and [glass effects](../motion/source/thief_sound.py) afterwards. The two taps at 1.90 and 2.17 seconds match the opening rehearsal’s 00:00:46.90 and 00:00:47.17. Use one set of taps when joining the opening.

The calf’s nuzzle rings softly at 0:16.09. A falling pitch and a short brush of filtered noise mark the yarn giving way at 0:19. Follow the hoof contacts toward the right curtain. Pip’s two muted pats land at 22.625 and 23.25 seconds. The raised boot returns to the frost at 26.125. There are no voices or music in the review.

The encoded mix measures −25.4 LUFS integrated, 1.0 LU of loudness range and −11.0 dBTP. Both channels matched the master without a timing offset at 68 points. I listened to the full mix in mono. Stereo placement still needs a speaker check.

### B33 · All Aboard

The [opening](../North%20Pole%20Express.md#b33--all-aboard) leaves room for [the conductor](../North%20Pole%20Express.md#the-conductor) at 0:04, 0:20 and 0:38. The door closes at 10.14 seconds. Steam escapes at 10.91. The first wheel pair at 13.60 sets off three soft brass contacts at 13.631, 13.685 and 13.721. The paper comes close at 36.84 and the punch clicks at 37.436, just before the line beside the window.

[Boarding](source/boarding.py) reads the wheels by distance from the same recording as B24. From 28 to 31 seconds the two readings line up as we ease into the steady mix. Drive the suspension before adding footsteps, brass, ticket and glass. Disable the rehearsal taps in [the opening effects](source/mix.py) and add [Pip’s sounds](../motion/source/thief_sound.py) once at 0:45. The two taps land at 46.90 and 47.17 seconds. Keep the full stereo track running through both ends of his visit. There are no recorded voices or music.

The encoded mix measures −26.8 LUFS integrated, 8.1 LU of loudness range and −11.0 dBTP. The latch lifts highest at 13.625 seconds, six milliseconds before the first click. Both channels matched the master with zero sample offset at 220 points. The full listening check was in mono. Stereo placement still needs a speaker check.

### B34 · North Pole Express

The [six-minute film](../North%20Pole%20Express.md#b34--north-pole-express) uses the [field recording](#field-recording) below and original synthesized sounds. A distant steam whistle answers the conductor at 0:06.72. There is no dialogue or score.

The [ride mix](../motion/source/short_sound.py) lines up the wheel beats near 1:28.42 and 3:21.27. The wheels keep their phase into the cloud at 4:40, then slow down with the carriage. The last rail joint comes at 5:12.80. The latch lands at 5:12.831, 5:12.885 and 5:12.921. The train stops at 5:14.

[The little sounds at the window](../motion/source/arrival_sound.py) follow the animation. The harness bell sounds only on larger swings of the calf’s head. The two taps at 5:18.375 and 5:18.6875 recall Pip’s first visit. At 5:33 the wool becomes frost. The sound follows the arc of the throw to the catch on Pip’s cap at 5:37.5. The closing ticket brings the bell close to our seat.

The MP4 carries 48 kHz stereo AAC at 224 kbps. It measures −26.2 LUFS integrated, 9.0 LU of loudness range and −9.4 dBTP. Both channels matched the 24-bit master with zero sample offset at 825 positions, including the edits and the last latch strike. The listening check covered all six minutes in mono. Stereo placement remains untested on speakers.

## Field recording

Ural-66 recorded [Стук колёс поезда (Knocking wheels of train)](https://commons.wikimedia.org/wiki/File:Стук_колёс_поезда.ogg) in a railway carriage on 13 November 2014. Wikimedia Commons lists the recording under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The source file was retrieved on 14 December 2026 UTC. Its SHA-256 digest is `3319448a22e30ee1ca36a4c5ef98e14e062077b1c985ce166e80ebf6a0df30b5`.

The opening uses a section starting around 2 minutes 27 seconds. The steady ride uses a section starting around 7 seconds. The sketches vary playback speed, soften sustained midrange noise, add short interior reflections, reinforce wheel impacts and mix in original synthesized room sound and effects. The downloadable MP3 files are 48 kHz stereo at 192 kbps.

Suggested credit for a cut using this recording

> Train wheels recorded by Ural-66, via Wikimedia Commons (CC0 1.0). Edited and mixed for North Pole Express.

## Rebuilding the sound

The project includes the [source recording](source/rail.ogg), [mix script](source/mix.py) and [Python dependencies](source/requirements.txt). The script renders both tracks in a fixed order with a fixed random seed. From the project folder with these packages installed, run `python3 sound/source/mix.py output` to make the two stereo 24-bit WAV files in the output directory. The rehearsal cues are in the separate [conductor script](../Conductor.pdf).
