# North Pole Express

*A three-hour Christmas journey from a single window seat.*

[Project index](README.md) · [Story](#the-window-that-knows-the-way) · [Route](#the-night-run) · [Conductor](#the-conductor) · [Test notes](#test-notes-for-production)

## Start here before making a shot

Use the closest successful shot as the starting point. The story below describes the full journey. This table records what we have actually tried and which choices carry forward. Keep the approved references intact. When a test earns a change, update the relevant row and record what improved, the shot ID and how to repeat it.

| Element | Starting point for the next shot | What to check before extending it |
| --- | --- | --- |
| Miniature world | [B1](motion/B1-handcrafted-miniature.mp4) for felt animals, textured wool, carved wood and winter light. Use softened edges, irregular painted boards and the same soft snow on the rooftops and peaks. Save visible stitches for a few seams in the hills. | Compare a frame at viewing size. A wooden house and a felt mountain should look as though they share one miniature set, with the same direction of light and scale of detail. |
| Window seat | [B21](#b21--lamplight) is the approved view, based on [B14](mockups/B14-vertical-curtain.png). Keep the low sill, cocoa on the left, both curtains and a little walnut beyond the right jamb. Leave the hanging star out of the window. | Check the rim and the hole in the handle as snow and dark trees pass behind them. Keep the cup planted on its coaster. |
| Carriage movement | Use [B22](#b22--a-little-sway) for the slight rise and fall at cruising speed. Let the brass caps, loose strands and wool hems settle at their own rates. Keep the braid tied. | Compare with the [station departure](pilot/North%20Pole%20Express%20-%20Mo%20i%20Rana.mp4) at 0:13. Leave stretches of stillness. Save the little lift of the latch for an occasional stronger joint. Time the sound to the latch landing. |
| Sky and water | Use [Mo i Rana at 0:56](pilot/North%20Pole%20Express%20-%20Mo%20i%20Rana.mp4) for the first stretch of evening. Keep one sky clock across shots. Let changes in bearing and time move the moon, stars and moonlit path together. | Compare adjacent shots at speed. Ease the last light out of the horizon. Keep the same ripples and indigo base, with less chop in a sheltered inlet. Let the reflections break into streaks beneath the actual lamps. |
| Passing scenery | [B12](motion/B12-passing-the-island.mp4) and the moving landscape in [B15](motion/B15-Pips-first-snowflake.mp4). Use [the window renderer](motion/source/window_seat.py) at 48 fps with a 1/96-second exposure. | Watch a moving clip. The island must pass the window, distant peaks must drift, and nearby objects should remain comfortable to watch. Place the track, train and scenery in the same world. Keep the cup still for now. |
| Wildlife outside | Start with B1's **local Wan 2.2 image-to-video** method for short performances. A standing animal turning to watch the train was especially convincing. | Review feet, weight shifts, eyes, silhouette and size across the take. B1 only tested small gestures. Check a leap or walk separately. Keep travel and camera timing under control when combining layers. |
| Pip on the glass | [B16](mockups/B16-simpler-Pip.png) for the plain coat, one scarf tail and trousers fitted into the boots. [B17](motion/B17-the-little-hop.mp4) tests a folded beanie and a Wan reaction beginning at 11.5 s. Use [the articulated drawing](motion/source/pip_coat.py) to start each performance. | Check the hat, scarf, eyes and both boot cuffs in several poses. Generate short reactions in isolation. Check the acting against the other character. Keep the timed magic under direct control. |
| Magic and contact | Keep the [snowflake path](motion/source/snowfall.py), branching frost, reveal and mitten contact on the same clock. Pip lives on the pane. | Watch at normal speed. The flake should dissolve into the creature, leaving its chest clear. A planted hoof stays on its frost branch. Check leg lengths and the nose against the moving mitten. |
| Sound and review | Use [B20](motion/B20-the-quiet-minute.mp4) for the pace of a quiet stretch and the [carriage mix](sound/Source.md#the-quiet-minute) for the ride along the inlet. Use [B23](#b23--the-brass-latch) when the window latch moves. Keep the conductor script for a later recording. | Use one still for a design choice or one short clip for movement. Check both in the actual framing. Keep review files separate from temporary renders. |

For new experiments, see [animation guidance](docs/animation.md) and [external model prices](docs/model-pricing.md). Local Wan 2.2 remains the starting point.

### How to reuse a performance

The [shot settings](motion/source/shots.json) hold the prompts, seeds and frame counts. The [dependency manifest](motion/source/dependencies.json) pins the engine and model files. The original B1 ran inside Docker on a 12 GB RTX 3060 with ComfyUI, Wan 2.2 I2V 14B FP8 and the four-step LightX2V adapters. [Inference](motion/source/inference.py) runs each expert separately and uses system RAM. [Finishing](motion/source/finish.py) slowed the first 52 frame intervals of the 81-frame, 1024 × 576 source and used RIFE 4.26 for the five-second, 32 fps study. The window tests subsequently established 48 fps for the journey.

From the project root, use the [pinned Python environment](motion/source/requirements.txt) with CUDA. The window renderer also needs EGL. Keep the model cache across shots. Set `NPE_CACHE` to reuse an existing cache. Its default is `~/.cache/north-pole-express`. Check for an existing copy before fetching about 38 GB.

- The current Docker session has verified weights in `/tmp/npe-motion/models`. While it exists, use `NPE_CACHE=/tmp/npe-motion /tmp/npe-frost/run motion/source/render.py Calf17 Pip17` to reuse or regenerate the two isolated performances. This cache is temporary. Replacing the container can remove it.
- In a new environment run `python motion/source/render.py --fetch` to fill or verify the selected cache. Run `python motion/source/render.py B1` to rebuild the original study. Use `--finish-only B1` for timing and finishing changes when its matching lossless take is already cached.
- Run `python -m unittest discover -s motion/source` to check frost contact, the hop, land and water placement, and the motion of the ridges. With EGL available, this also checks the cocoa cup against bright snow. The tests require no model downloads.

## The window that knows the way

*Story proposal for the full film. The short window tests explore the first part of the encounter. The pom-pom gag and conductor are still to come.*

Through the glass comes a warm call from the platform. “All aboard! All aboard for the North Pole!” A door closes. The brass latch trembles as the train pulls away.

> “Good evening, everyone. Welcome aboard the North Pole Express. Tickets, please.”

A click of the ticket punch. “Thank you. Oh, you got my favorite window.” A mitten wipes a circle in the frost. It’s working from the outside.

Up pops Pip, a little elf made of frost. A snowflake spins out of his mitten and branches into a reindeer. It blinks, sniffs his mitten, nips the red pom-pom off his hat and trots out of sight along a curl of ice. Pip feels the top of his hat. Then he checks under one boot.

### The secret

The things Pip draws are waiting for us farther up the line. Sometimes we see them just seconds later. Sometimes it takes most of the night.

### The last stop on the map

Bodø is where the real railway ends. Pip draws a silver curve across the glass. We round a bend. The lit windows of the cars ahead and their reflections in the black water follow the very line he drew. The harbor wall ended a little way back.

The wheels never miss a beat.

### From our seat

Keep four-fifths of the frame open to the view. Look a little forward so we can see our own train on bends. A sliver of walnut, a wool curtain and the brass latch make the seat feel lived in. In darker stretches we catch the conductor’s reflection moving down the aisle.

## The night run

Follow the northern stretch of Norway’s Nordland Railway in compressed time. The geography stays recognizable. Only signs, changing trees and mountain silhouettes give away the route. Times are hours and minutes into the film.

| Elapsed | Place | What drifts past the window |
| --- | --- | --- |
| 00:00 | Mo i Rana | The conductor calls from the platform. As we pull away at blue hour, he comes through for tickets. Pip appears before the first minute is out. |
| 00:24 | Saltfjellet | Snow replaces the trees. Stone pyramids mark the Arctic Circle. Reindeer lift their heads. Pip makes a replacement pom-pom from snow. He tips his cap and it rolls away. |
| 00:49 | Down to the fjords | Pines take the place of spruce. In a short tunnel we see the carriage reflected in the glass. The paper stars have come off their strings and are drifting down the aisle. |
| 01:13 | Bodø harbor | At the last real station, Pip draws the silver curve. We follow it out across the sea, with the first stars shining beneath the wheels. |
| 01:27 | Lofoten and open water | Red fishing cabins give way to open sea. A whale surfaces beside the train. Long after it dives, a constellation in the same shape swims on beside us. |
| 01:55 | Svalbard | A frost bear yawns under Pip’s brush. Beyond a glacier, a real cub clambers up onto the ice, settles against its mother and gives exactly the same yawn. |
| 02:23 | The lanterns | Warm dots on the horizon turn into a line of lamps. Elves on tall ladders are hanging little lengths of the northern lights between them. Workshop roofs appear. |
| 02:50 | North Pole station | Santa plucks a red pom-pom from a reindeer’s antler and hands it to Pip. The deer leans in again. Pip clamps both mittens over his hat. The final few minutes settle into lamplight, slow breath and snow. |

Give Pip five brief visits in three hours. Stage the animals far enough away to give a child time to point them out. Leave six quiet minutes at the platform before the picture fades.

The [Nordland Railway guide](https://www.visitnorway.com/plan-your-trip/getting-around/by-train/nordland-line/) describes the river, stone markers, reindeer and change of forest. The train beyond Bodø is imaginary. The far north draws on [Lofoten in winter](https://www.visitnorway.com/places-to-go/northern-norway/the-lofoten-islands/winter/) and the [Norwegian Polar Institute’s account of Svalbard bears](https://npolar.no/en/species/polar-bear/).

## The conductor

*Five short cues. Times mark the start of each line in the film.*

He knows every bend in this railway. Most of the time he’s talking to a whole car of people. Only once does he lean in to share a little secret.

### 00:00:04 from the platform

> “All aboard! All aboard for the North Pole!”

Let “board” ring out. Aim the second call down the platform. We hear it through glass.

### 00:00:20 to the whole carriage

> “Good evening, everyone. Welcome aboard the North Pole Express. Tickets, please.”

Reach the back row. Pause, then start down the aisle on “Tickets, please.”

### 00:00:38 beside the window seat

> “Thank you. Oh, you got my favorite window.”

Let the ticket punch click first. Lower your voice as you hand back the ticket.

### 01:16:00 leaving the harbor

> “That was our last stop on the map, folks. Next stop, the North Pole.”

Make this sound entirely routine. Leave a beat after “folks” for the turn out to sea.

### 02:51:00 to the whole carriage

> “North Pole! End of the line. Merry Christmas, everyone.”

Call the station down the aisle. Pause for the doors, then wish everyone well.

### Recording the part

Record two takes of each cue in a quiet room. Keep the microphone still. Vary how far you project and leave a few seconds of silence at each end. We’ll add the platform, glass and ticket punch in the mix.

### Between the calls

Let the wheel rhythm follow the train’s speed. A spoon taps china. A giggle fades down the aisle. Keep passengers, conductor and train on separate tracks. Start without music and let the arrival settle into six quiet minutes of snow.

## How we would make it

### The look

Use the handmade miniature look of Style B. Through warm carriage glass, the world has the scale of a model railway. A tree slides by, the hillside behind it moves slowly and the mountains barely shift. Pip and his creations occupy the surface of the glass. Keep the viewpoint comfortable and let the carriage settle between bumps.

### The method

The current window uses a fixed carriage, a moving 3D landscape rendered with ModernGL, and hand-drawn, articulated frost rendered with Skia. Keep the layers independently reusable. Before a turn into the aisle, test a [Blender](https://www.blender.org/features/rendering/) carriage against B14. Try Cycles for the interior and [EEVEE](https://docs.blender.org/manual/en/latest/render/eevee/index.html) for moving exteriors. Use the same route and speed to drive the wheel rhythm, passing scenery and cars ahead.

Shape a few real ridgelines with [Norwegian elevation data](https://www.kartverket.no/en/api-and-data). Vary trees, weather, lights and sound on different cycles. Give the landmarks, Pip and the arrival unique animation. Render in short sections, match motion at the joins and assemble the film with [FFmpeg](https://www.ffmpeg.org/ffmpeg-all.html).

### Extending a successful shot

1. Test a short movement at review resolution. Watch it at full speed. Check a frame beside B1 or B14 to catch drift in materials, lighting and viewpoint.
2. Extend to a minute with the same assets and settings. Check motion on a TV and time a short sample at the proposed delivery resolution.
3. Play a ten-minute stretch while doing something else. Listen for obvious repeats, check for flicker and see whether a quiet stretch is pleasant on its own. Use the result to set the render budget and schedule.

### Feasibility and release

Start with free tools on the 12 GB RTX 3060. In a temporary Docker setup, Blender 5.2.5 rendered its default scene in Cycles at 1080p and EEVEE at 1080p and 4K. FFmpeg encoded and decoded the clips. Time a full forest scene before pricing a rental.

Three hours at 48 fps means 518,400 frames. At one second per frame the render would take 144 hours. Reusing layers can bring that down. Check [YouTube upload settings](https://support.google.com/youtube/answer/1722171?hl=en) and [long upload requirements](https://support.google.com/youtube/answer/71673?hl=en) before choosing the final bitrate.

Use original characters and recordings. For supporting assets, start with [Poly Haven](https://polyhaven.com/license) and individually checked [CC0 recordings](https://freesound.org/help/faq/). Keep a source and license log for every outside asset, including terrain and sound, and credit contributors in the video description.

---

## Test notes for production

### B23 · The brass latch

[Play the 12-second excerpt](motion/B23-the-brass-latch.mp4) · B22 picture · Approved latch sound

Listen at **0:04**. The wheels nearly masked the original taps in B22. The [new mix](sound/source/latch.py) gives the first landing a short brass clink and lets the next two die away. The sound uses the three low resonances of the [Mo i Rana door catch](sound/source/mix.py) with a lighter, higher rattle from the hinge pin. The rest of the ride keeps its original level.

Run `python sound/source/latch.py --output B23-review.mp4` with the [sound dependencies](sound/source/requirements.txt) and FFmpeg. The script rebuilds the quiet minute, adds the brass at the hinge contact times below and copies the approved B22 picture. For future shots, calculate the carriage motion from the original mix before adding the close latch sound.

### B22 · A little sway

[Play the 12-second excerpt](motion/B22-a-little-sway.mp4) · 1920 × 1080 at 48 fps · Approved carriage motion

This is 0:12–0:24 of [B21](#b21--lamplight). Look at the mountains first. At the station in Mo i Rana, the impression of rising and falling came mostly from the platform moving relative to the fixed sill. In B22 the camera rides on the suspension and the seated observer lags slightly behind it. The sill travels about 1.7 pixels vertically at 1080p. The cup, frost and brass mounting plate move with it.

At **0:03.945** the wheels strike a joint. The brass flap lifts, then meets the stop at **0:03.976**, **0:04.030** and **0:04.066**, with each bounce smaller than the last. These contacts were already present in [the quiet mix](sound/source/quiet.py). The excerpt adds only a short fade at each end. In a long cut, use occasional strong impacts and allow long gaps between rattles.

The [motion model](motion/source/suspension.py) uses the wheel recording and a separate response for the car, passenger, tassel cords, loose yarn and hems. The [Blender rig](motion/source/curtain_rig.py) moves the original [B21 geometry](motion/source/drapery.py). The [window shader](motion/source/cabin.glsl) projects the scene and the nearby woodwork from the same seat. The camera and cloth use the absolute time of the ride, including the movement before this cut.

#### Rebuilding B22

Run [the cabin renderer](motion/source/cabin.py) in the B21 motion environment. Supply a separate Python executable with `bpy==5.2.5` and NumPy for the fabric.

```sh
python motion/source/cabin.py --engine /path/to/blender-python --cache /tmp/npe22/cache --output B22-review.mp4
```

In the current container the two Python commands are `/tmp/npe-frost/run` and `/tmp/npe-pilot/bl`. The default cut uses `--start 12 --duration 12 --width 1920 --samples 56`. Timing comes from the whole quiet minute. Use another start and duration within that minute to review a different stretch.

The RTX 3060 took about 17 minutes for 282 fabric poses and 94 seconds to render 576 frames of the ride. For very small movements, the renderer blends two nearby poses with less than half a pixel of travel between them. The fastest movements get a fresh pose every frame. Keep the fabric cache for camera and latch revisions. Before extending this across the film, test reusing the rendered fabric from quiet stretches and reserve fresh simulations for distinct bumps.

### B21 · Lamplight

[Play the 36-second excerpt](motion/B21-lamplight.mp4) · 1920 × 1080 at 48 fps · Approved picture reference

This starts on the same frame of the journey as B20. The train speed, carriage position, landmarks, snowfall timing and [quiet mix](sound/Source.md#the-quiet-minute) carry over. The sound fades over the last 0.8 seconds of the excerpt. The clearing comes later in the full minute.

- **0:05** · The old blue lake had darkened the edges of the cocoa cup, especially against snow. [The window shader](motion/source/evening.glsl) estimates the original edge coverage and fills it with glaze from the adjacent porcelain. Check the rim, marshmallows and both edges of the handle. The paper star and its thread are gone. [Blender curtains](motion/source/drapery.py) give the yarn, cords and tassels their own light and shadow.
- **0:20** · [The village](motion/source/joinery.py) has timber trim, wool snow over the eaves, a round clock and rows of weathered copper tiles on the green spire. The star on top belongs to the tower. [The hills and far forest](motion/source/moonrise.py) share the camera with the village, so the stitched ridges pass at their own distances.
- **0:34** · The [departure sky and ripple pattern](pilot/source/firmament.py) now feed both renderers. The small moon stays to the left on this straight section. Its light sets the direction of the shadows and glints on the water. The aurora uses the pilot’s strands, starting a minute into the sky clock. The water shader projects ripples into the inlet and spreads the bridge lamps into broken amber streaks.

#### Rebuilding B21

With the same environment as [B20](#rebuilding-b20), use a fresh output path.

```sh
python motion/source/winter_line.py --view B21 --width 1920 --duration 36 --cache /tmp/b21-reel --output B21-review.mp4
```

Omit `--duration 36` for the full minute. The first 36 seconds took 4 minutes 35 seconds to render and encode on the RTX 3060. The lossless sections occupy 2.75 GB. A change to a shared shader or rendering script starts a new cache even when the picture stays the same. To check a few poses inexpensively, replace `--width 1920` with `--width 640 --samples 6 --inspect 5 20 34 53.5`.

The [curtain texture](motion/source/sets/curtains.png) is included. To revise the fabric itself, use a separate Python environment with `bpy==5.2.5` and NumPy and run `python motion/source/drapery.py --output /tmp/curtains-review.png --samples 128 --scale 3`. Add `--cpu` for a machine without CUDA. The curtains are static from this seat. A turn into the aisle will need the cloth and window placed in the carriage.

### B20 · The quiet minute

[Play the one-minute cut](motion/B20-the-quiet-minute.mp4) · 1280 × 720 at 48 fps · The pace works for background viewing. B21 revises the picture.

The question is whether a child can put the film on in the background, look up now and then, and still feel the train going somewhere. There is no narration or music. The train travels 371 metres in one shot. This is an invented stretch of fjord for testing the ride. It has no fixed place on the final map.

| Elapsed | What to look for |
| --- | --- |
| 0:00–0:15 | The lighthouse passes between the nearer firs. Beyond it the stitched peaks move much more slowly. |
| 0:15–0:30 | Two fishing boats, a clock tower and the lamps on the quay come into view. Watch whether the water below the village feels calm at normal speed. |
| 0:30–0:45 | A separate branch line crosses the inlet. Look through the five arches and past the red house as it draws level with the train. |
| 0:45–1:00 | The closest trees give way to a clearing. The stag lifts his head, the calf turns and the doe keeps grazing. Look for the stag’s breath just after 0:53. |

#### Rebuilding B20

From the project root, with the motion dependencies, EGL and FFmpeg available, run

```sh
python motion/source/winter_line.py --output B20-review.mp4 --cache /tmp/b20-reel
```

Choose a fresh output name. Omit `--cache` to discard the intermediate picture after encoding. With it, a restart or remix can reuse finished six-second sections. Each section samples the same absolute timeline. The audio runs continuously across all ten. For an inexpensive silent pose check, add `--width 640 --samples 6 --inspect 4 21 34.5 41.5 52 53.5 54`. Use a continuous clip to assess motion.

- **Scenery** · [The route](motion/source/winter_line.py) builds the land, the rows of firs and the clearing. [Miniatures](motion/source/miniatures.py) places a landmark once, in metres, using its centre crossing time and distance from the train. [Harbour](motion/source/harbour.py) builds the houses, lighthouse, fishing boats and stone bridge. The [renderer](motion/source/journey.py) uses the same camera for objects and reflections and retains the B14 carriage. The 1/96-second shutter uses 56 samples. Visibility follows each section’s actual bounds, which avoids B19’s snowbank cutoff beyond 30 seconds.
- **Reindeer** · The built-in image generator made the [grazing pose](mockups/Herd20-grazing.png) using B1 as the style reference. The [art prompt](mockups/Prompts.md#herd20--grazing-reindeer-for-b20) is saved alongside the other studies. [Local Wan 2.2](motion/wan/Herd20-3f23b122c691a620.mkv) made 81 frames at 1024 × 576. [The herd code](motion/source/herd.py) uses RIFE to retime the take, removes the green and sets each animal at a different distance on the snow. The camera advances at 48 fps while the acting advances at 24. Each shadow follows the pose. The rendered animals occupy three planes. A camera that circles them would need new views.
- **Reusing the take** · The [selected transparent layer](motion/source/performances/Herd20.mkv) travels with the source, so a normal render needs no model download or network. With the model cache configured, `python motion/source/herd.py --bake /tmp/Herd20-review.mkv` rebuilds the layer from the archived take. Only use `python motion/source/render.py Herd20` for new inference. Check the hoof centres, crop boundaries and breath timing again after changing the [prompt or seed](motion/source/shots.json).
- **Sound** · The [carriage mix](sound/Source.md#the-quiet-minute) uses the CC0 wheel recording with original local effects. No external model credits were spent on this shot.

#### Timing the ride on the RTX 3060

At each resolution we timed six consecutive frames at 4.3, 21, 33.9, 45.4, 53.5 and 59.2 seconds, after warming up the renderer. All used 56 samples. The estimates cover picture rendering only and exclude setup, Wan, sound and encoding.

| Frame size | Mean time per frame | Dense firs at 0:45 | Estimated time for one minute at 48 fps |
| --- | ---: | ---: | ---: |
| 1280 × 720 | 111 ms | 158 ms | 5 min 21 s |
| 1920 × 1080 | 142 ms | 204 ms | 6 min 48 s |
| 3840 × 2160 | 295 ms | 440 ms | 14 min 10 s |

The complete 720p picture cache took 2.28 GB. Rebuilding the sound and encoding from those sections took 12 seconds. Keep a rolling cache when working on longer stretches. The 3D scenery renders at the requested size. For a 4K finish, revisit the 1672 × 941 B14 interior and the 1024 × 576 source for the reindeer before committing to a full render.

### B19 Skybound

[Review the 30-second cut](motion/B19-skybound.mp4) · 720p at 48 fps · Awaiting feedback

The cottage passes the window before two taps announce Pip. The glass performance reuses B17 with a six-second lead-in. At 0:20 the calf touches Pip’s hand. A spark carries the viewer’s eye toward the ridge, where the B18 Wan 3.0 Prime calf bounds through the aurora at 0:23–0:27. This tests whether the two performances read as the same calf. Keep B14 framing and the cup still for this test.

Run `python motion/source/window_seat.py --view B19 --output B19-review.mp4` from the project root with the motion dependencies installed. [Skybound](motion/source/skybound.py) controls the transition, flight and [sound cues](sound/Source.md#skybound). No new model calls are needed with the existing takes.

### B18 calf comparison

[Watch all four takes](motion/B18-calf-comparison.mp4) · [Shared starting image](motion/B18/Calf18.png) · [Calf18 settings](motion/source/shots.json)

Each model received the same first frame, prompt and seed. The silent comparison plays the first five seconds together, then repeats them at half speed without motion interpolation. The original frame rates differ. Keep B17 unchanged while evaluating.

| Original | Source | API charge | What to watch |
| --- | --- | ---: | --- |
| [Local Wan 2.2](motion/B18/wan-2.2-local.mp4) | 432p, 16 fps | $0 | Strong push-off. The hop becomes a long bound with an extra recovery step. |
| [Wan 3.0](motion/B18/wan.mp4) | 720p, 30 fps | $0.30 | Small hop with blue sparkles and closely overlapping front legs. |
| [Wan 3.0 Prime](motion/B18/prime.mp4) | 720p, 30 fps | $0.49 | Clear crouch and soft landing. The front hooves come close together as it settles. |
| [Seedance 2.5](motion/B18/seedance.mp4) | 720p, 24 fps | $1.16523 | Long floating leap with a warm glow and a trail of sparks. |

OpenRouter charged $1.95523 in total on 14 December 2026. Prime is the strongest candidate for the grounded hop in this test. The choice is still open.

### Window seat and motion

Use **48 fps with a 1/96-second exposure** for passing scenery. This was the preferred third pass in the [village comparison](pilot/Village-motion-comparison.mp4). It uses a new camera position for every frame. Keep the handmade rhythm of the characters by testing held poses separately.

[B8](mockups/B8-quiet-window.png) established the everyday view from the right-hand window seat, with a low sill, a small mug on the left and a richly textured wool curtain. B21 clears the hanging star from the glass. When Pip appears on the far end of the pane, the snowflake leaves his mitten and branches into a reindeer, dissolving into the frost as the animal takes shape.

The [eight-second window test](motion/B8-quiet-window.mp4) ended before the train drew level with the island. The fixed background made the island feel adrift. [B10](mockups/B10-curved-frame.png) revealed the upper frame. [B11](mockups/B11-curtain-corner.png) added the preferred matching curtain in the top right.

[B12](mockups/B12-window-margin.png) leaves a narrow strip of walnut beyond the right jamb. In the [12-second motion test](motion/B12-passing-the-island.mp4), the train passes closer to the island at the same speed as before. The cottages move slowly and the peaks move even less. Twice, the cocoa rocks gently for a few seconds while the mug stays put. Keep the view steady for this test. Turning into the carriage will require a separate camera test.

[B13](mockups/B13-matching-curtain.png) brings the matching red curtain down the right side. [B14](mockups/B14-vertical-curtain.png) keeps the preferred B12 framing and clears the upper-right curve of the woodwork. For the Blender interior, hang the curtain in front of the walnut as a separate piece. Let its folds fall toward the tieback and cast a soft shadow on the wood.

In [B15, Pip’s first snowflake](motion/B15-Pips-first-snowflake.mp4), Pip grows out of the frost beside the mug. At six seconds a crystal lifts from his mitten. It circles back and dissolves into the branching outlines of a reindeer. At fourteen seconds the calf touches its nose to his palm. This 15-second test uses B14 for the carriage, with the scenery and ice moving at 48 fps. Pip holds his poses for two or three frames and the calf for two. The soundtrack is train ambience alone.

[B16](mockups/B16-simpler-Pip.png) shows frame 320 with one scarf tail, a plain coat and legs fitted to the boot cuffs. The outfit worked. The deep notch in the hat made the tip look like an extra piece. The calf still used B15's motion, which began in the air and allowed leg segments to change length.

#### B17 · The little hop · awaiting review

[Play the 15-second test](motion/B17-the-little-hop.mp4). The flake leaves Pip's hand about six seconds in. The calf forms standing, tests the frost with a hoof, hops once and nuzzles the mitten. Keep the standing pose as the starting frame for a new take. A reveal during the jump is still possible by changing when the frost uncovers the calf.

| Take in [shots.json](motion/source/shots.json) | What worked | What carries into the window |
| --- | --- | --- |
| `Pip17` · 448 × 512 · 41 source frames | The head tilt, floating scarf and delighted smile survived the change to a beanie. The closed-eye hold lasted through much of the action. | At 11.5 s the original drawing hands off to the Wan footage. [Pip's reaction](motion/source/pip_performance.py) shortens that pause and uses RIFE for 84 transparent frames played at 24 fps. The hand position comes from the actual take. |
| `Calf17` · 640 × 512 · 49 source frames | Wan gave the calf a tentative step and an asymmetric push-off. A few hoof edges doubled and the calf finished looking up. | [The calf drawing](motion/source/frost_calf.py) follows the shoulder and hip motion tracked from Wan. The feet have separate takeoff and landing times. The leg lengths stay fixed. The neck and head turn to meet the moving mitten. The fast part of the hop plays at 48 fps. |

To replay the shot, use `python motion/source/window_seat.py --view B17 --output B17-review.mp4` from the project root. The selected Pip layer in `motion/source/performances/Pip17.mkv` and the calf's motion curves are part of the source. The render needs neither Wan nor a network connection. For a new Pip take, use the same model cache for `render.py Pip17` and `python motion/source/pip_performance.py --bake new-reaction.mkv`. Check the new mitten position and timing before changing the selected layer.

**Cocoa motion can wait.** The flat tilt in B12 was a first test. If we revisit it, keep the mug planted and imagine a gentle tap on its side. A faint ring of ripples forms on the cocoa. As the waves reflect off the rim and overlap, some patches briefly rise while others settle. Let the whole pattern fade back to stillness.

[B9](mockups/B9-turn-toward-the-aisle.png) sets the mood for an occasional glance down the carriage. For the interior pass, give the children's bench and the seat in front of us the same physical dimensions. Align matching rows with even spacing on both sides of the aisle. Let perspective from our seated eye position determine their apparent size. Keep the cup and curtains in place as the view turns. The paper stars can hang over the aisle.

<details>
<summary>Docker, timing assumptions and how to repeat the check</summary>

The December 2026 check used Python 3.13, Blender’s `bpy==5.2.5` module and the FFmpeg binary from `imageio-ffmpeg==0.8.2` in an isolated environment. The device was a GeForce RTX 3060 with 12 GB of memory. All rendering used Blender’s default cube, camera and light. No film assets were made for this check.

- **Cycles** rendered three 1920 × 1080 frames at eight samples with CUDA selected and CPU rendering disabled.
- **EEVEE** rendered five frames at each of 1920 × 1080 and 3840 × 2160 at 16 samples. The Blender process registered graphics activity on the 3060. FFmpeg encoded test files as H.264 with a silent stereo AAC track and decoded them successfully. These were short compatibility checks.
- **Graphics setup** required more than CUDA. For a future container, expose NVIDIA `compute,utility,graphics` at launch and supply the standard EGL, GL and X11 client libraries. See [NVIDIA’s Docker guidance](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/docker-specialized.html). The temporary test used local copies of the missing system libraries and NVIDIA graphics libraries matching the host’s 620.73.04 driver. The host driver and container configuration stayed unchanged. The test did not need a desktop session.
- **Storage** is a reason to work in chunks. One minute of raw 8-bit 4K RGB at 48 fps is about 72 GB. Encode short, restartable sections and retain the project, route timing and seeds needed to reproduce the frames. Keep the audio continuous across cuts. Budget space for the final file as well as its parts.

For a useful forecast, time a dense forest, an open stretch of sky and water, and the busiest part of a station. Include glass, snow, moving shadows, image transfer and encoding. Measure the cost of combining layers separately. Check the dark sky on a TV after compression for color bands, the tree line for flicker and the stereo mix at conversation volume.

| Seconds per finished frame | Render time for 518,400 unique frames |
| ---: | ---: |
| 0.10 | 14.4 hours |
| 0.25 | 36 hours |
| 0.50 | 72 hours |
| 1.00 | 144 hours |
| 2.00 | 288 hours |

These are arithmetic scenarios. The time spent designing, animating, rendering revisions and checking the final film is additional.

</details>
