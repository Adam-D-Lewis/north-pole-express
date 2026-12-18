# North Pole Express

*A three-hour Christmas journey from a single window seat.*

[Project index](README.md) · [Story](#the-window-that-knows-the-way) · [Route](#the-night-run) · [Pip](#pips-five-visits) · [Conductor](#the-conductor) · [Test notes](#test-notes-for-production)

## Start here before making a shot

Use the closest successful shot as the starting point. The story below describes the full journey. This table records what we have actually tried and which choices carry forward. Keep the approved references intact. When a test earns a change, update the relevant row and record what improved, the shot ID and how to repeat it.

| Element | Starting point for the next shot | What to check before extending it |
| --- | --- | --- |
| Miniature world | [B1](motion/B1-handcrafted-miniature.mp4) for felt animals, textured wool, carved wood and winter light. Use softened edges, irregular painted boards and the same soft snow on the rooftops and peaks. Save visible stitches for a few seams in the hills. | Compare a frame at viewing size. A wooden house and a felt mountain should look as though they share one miniature set, with the same direction of light and scale of detail. |
| Window seat | [B21](#b21--lamplight) is the approved view, based on [B14](mockups/B14-vertical-curtain.png). Keep the low sill, cocoa on the left, both curtains and a little walnut beyond the right jamb. Leave the hanging star out of the window. | Check the rim and the hole in the handle as snow and dark trees pass behind them. Keep the cup planted on its coaster. |
| Carriage movement | Use [B33](#b33--all-aboard) for departures and [B25’s quiet ride](#b25--the-paper-stars) at speed. The extra rocking in B26 was too strong. Keep [B22’s](#b22--a-little-sway) separate movements of the brass caps, loose strands and wool hems. | Watch B33 at 0:12–0:14 for the gentle pull, brief latch rattle and delayed swing of the tassels. Let the sill settle between wheel impacts. Keep the horizon steady. Save the latch and its sound for a few strong joints. |
| Seeing the train ahead | Use [one continuous track](#b27--across-the-sound) for both ends of the train. Allow extra distance between our seat and the engine when a wider bend would hide it. | Follow our seat across the same bridge and through the same portal. Let a return bend restore the surveyed direction. Check the view on both sides of every tunnel. |
| Trees and shorelines | Plant on the finished snow surface after cutting bays and setting the limits of each scene. Keep the same seeds for the rest of the forest. For a bend like [Bodø](#b31--the-home-shore), build the approach all the way back to where the camera can see it. | Run the [ground check](motion/source/test_woodland.py). Look for exposed trunk ends in front of distant houses, lamps standing in water and trees visible through tunnel mouths. Check that the open sea stays clear after adding the felt folds and trees. |
| Sky and water | Use [Mo i Rana at 0:56](pilot/North%20Pole%20Express%20-%20Mo%20i%20Rana.mp4) for the first stretch of evening. Keep one sky clock across shots. Let changes in bearing and time move the moon, stars and moonlit path together. | Compare adjacent shots at speed. Ease the last light out of the horizon. Keep the same ripples and indigo base, with less chop in a sheltered inlet. Let the reflections break into streaks beneath the actual lamps. |
| Passing scenery | [B12](motion/B12-passing-the-island.mp4) and the moving landscape in [B15](motion/B15-Pips-first-snowflake.mp4). Use [the window renderer](motion/source/window_seat.py) at 48 fps with a 1/96-second exposure. | Watch a moving clip. The island must pass the window, distant peaks must drift, and nearby objects should remain comfortable to watch. Place the track, train and scenery in the same world. Keep the cup still for now. |
| Wildlife outside | Start with B1's **local Wan 2.2 image-to-video** method for short performances. A standing animal turning to watch the train was especially convincing. | Review feet, weight shifts, eyes, silhouette and size across the take. B1 only tested small gestures. Check a leap or walk separately. Keep travel and camera timing under control when combining layers. |
| Pip on the glass | Start with [B32’s first visit](#b32--the-pom-pom-thief) for the acting and [B16](mockups/B16-simpler-Pip.png) for costume details. Keep [one articulated Pip](motion/source/pip_coat.py) throughout. Use short isolated Wan takes for timing, as in [B17](motion/B17-the-little-hop.mp4). | Check the hat, scarf, eyes and both boot cuffs in several poses. Watch both characters together. Give the audience time to notice a surprise before Pip reacts. |
| Magic and contact | Keep the [snowflake path](motion/source/snowfall.py), branching frost, reveal and mitten contact on the same clock. Pip lives on the pane. | Watch at normal speed. The flake should dissolve into the creature, leaving its chest clear. A planted hoof stays on its frost branch. Check leg lengths and the nose against the moving mitten. |
| North Pole arrival | [B34](#b34--north-pole-express) brings B33’s carriage to a stop. Use the [platform camera](motion/source/polar_track.py) for both the miniature set and any object that crosses onto the glass. | Track the red yarn from the calf’s antler to Santa’s mitten, then across the glass to Pip’s hat. Check the lamp in front of the post elf and the last three brass contacts as the train slows. |
| Sound and review | Use [B20](motion/B20-the-quiet-minute.mp4) for the pace of a quiet stretch and the [carriage mix](sound/Source.md#the-quiet-minute) for the ride along the inlet. Use [B23](#b23--the-brass-latch) when the window latch moves. Keep the conductor script for a later recording. | Use one still for a design choice or one short clip for movement. Check both in the actual framing. Keep review files separate from temporary renders. |

For new experiments, see [animation guidance](docs/animation.md) and [external model prices](docs/model-pricing.md). Local Wan 2.2 remains the starting point. Keep OpenRouter’s Zero Data Retention (ZDR) on by default. If a take needs an exception, ask first and include the model, what would be sent and the estimated cost.

### How to reuse a performance

The [shot settings](motion/source/shots.json) hold the prompts, seeds and frame counts. The [dependency manifest](motion/source/dependencies.json) pins the engine and model files. The original B1 ran inside Docker on a 12 GB RTX 3060 with ComfyUI, Wan 2.2 I2V 14B FP8 and the four-step LightX2V adapters. [Inference](motion/source/inference.py) runs each expert separately and uses system RAM. [Finishing](motion/source/finish.py) slowed the first 52 frame intervals of the 81-frame, 1024 × 576 source and used RIFE 4.26 for the five-second, 32 fps study. The window tests subsequently established 48 fps for the journey.

From the project root, use the [pinned Python environment](motion/source/requirements.txt) with CUDA. The window renderer also needs EGL. Keep the model cache across shots. Set `NPE_CACHE` to reuse an existing cache. Its default is `~/.cache/north-pole-express`. Check for an existing copy before fetching about 38 GB.

- The current Docker session has verified weights in `/tmp/npe-motion/models`. While it exists, use `NPE_CACHE=/tmp/npe-motion /tmp/npe-frost/run motion/source/render.py Calf17 Pip17` to reuse or regenerate the two isolated performances. This cache is temporary. Replacing the container can remove it.
- In a new environment run `python motion/source/render.py --fetch` to fill or verify the selected cache. Run `python motion/source/render.py B1` to rebuild the original study. Use `--finish-only B1` for timing and finishing changes when its matching lossless take is already cached.
- Run `python -m unittest discover -s motion/source` to check frost contact, the hop, land and water placement, the motion of the ridges, carriage rocking and the views of the engine. With EGL available, this also checks the cocoa cup against bright snow and the clear glass below the top rail. The tests require no model downloads.

## The window that knows the way

*Story proposal for the full film. [B33](#b33--all-aboard) takes us from the platform through the first encounter. The conductor’s lines are for a later recording.*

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

[Open the route and elevation study](route/index.html) · [Jump to Pip’s five visits](#pips-five-visits)

Follow the northern stretch of Norway’s Nordland Railway in compressed time. Let a few signs, the change in forest and the shapes of the mountains give away the route. Keep the map off screen. The chapter times below are hours and minutes into the proposed film.

| Elapsed | Place | What drifts past the window |
| --- | --- | --- |
| 00:00 | Mo i Rana | The conductor calls from the platform. As we pull away at blue hour, he comes through for tickets. River glimpses and spruce follow the station lamps. |
| 00:24 | Saltfjellet | Snow replaces the trees. Stone pyramids mark the Arctic Circle. A reindeer raises its head. Let the light on the open plateau linger before the descent. |
| 00:49 | Down to the fjords | Pines take the place of spruce. In a short tunnel we see the carriage reflected in the glass. The paper stars have come off their strings and are drifting down the aisle. |
| 01:13 | Bodø harbor | The last real station. The lamps on the quay give way to the lights of our own train. The first stars shine beneath the wheels. |
| 01:27 | Lofoten and open water | Red fishing cabins give way to open sea. A whale surfaces beside the train. Long after it dives, a constellation in the same shape swims on beside us. |
| 01:55 | Svalbard | A glacier comes into view. A cub clambers onto the ice and settles against its mother. Leave time to notice their breath. |
| 02:23 | The lanterns | Warm dots on the horizon turn into a line of lamps. Elves on tall ladders are hanging little lengths of the northern lights between them. Workshop roofs appear. |
| 02:50 | North Pole station | The train slows into the platform. Santa is waiting with his reindeer. From 02:54 to 03:00 leave six quiet minutes of lamplight, slow breath and snow. |

The [Nordland Railway guide](https://www.visitnorway.com/plan-your-trip/getting-around/by-train/nordland-line/) describes the river, stone markers, reindeer and change of forest. The train beyond Bodø is imaginary. The far north draws on [Lofoten in winter](https://www.visitnorway.com/places-to-go/northern-norway/the-lofoten-islands/winter/) and the [Norwegian Polar Institute’s account of Svalbard bears](https://npolar.no/en/species/polar-bear/).

### A possible flight over the sea

One long climb between Lofoten and Svalbard would give the crossing a shape. These are proposed beats for the imaginary line. The chapter times and Pip’s visits stay where they are.

- **01:15–01:35 · Low over the water.** Stay close enough to see the ends of the fishing piers and their broken reflections. Pass the last red cabins in Lofoten. A whale surfaces twice, then shows its flukes. Give the rings time to disappear.
- **01:35–01:42 · The climb.** On a long bend the engine rises above the horizon first. Our coach reaches the same slope a little later. The lights of a fishing boat draw together below us. For a few seconds the window goes milky white and we catch the warm reflection of the carriage.
- **01:42–01:49 · Above the clouds.** A few stars dip together in the same rhythm as the whale. Its whole outline comes into view as it swims alongside. Let it slip away. Run faster here, with soft cloud banks at different distances and glimpses of dark water and ice through the gaps.
- **01:49–01:55 · Back down.** What looks like another bank of cloud resolves into the blue face of a glacier. Ease off the speed before the ice comes close. Settle back to a low, quiet ride in time for Pip and the bear cub.
- **01:55–02:50 · Across the ice.** After the bears, let broad black channels narrow between the floes. Drift past ridges of piled snow. One amber light becomes a line of lanterns, then the elves on ladders, then the first workshop roofs. Save the strongest aurora for this stretch.

Keep the wheels audible through the cloud. The first clue to our speed can be the spacing of the clacks. Let the rails carry every car along the same grade, with a gradual change in pitch as each pair of bogies reaches it. Leave long stretches between discoveries.

### Pip’s five visits

[B33](#b33--all-aboard) sets the timing of Pip’s first visit. The remaining four windows are proposed. Together they give Pip 1 minute 54 seconds in three hours. A child who missed a visit should still be able to enjoy the next one. The conductor never explains a trick.

| Film time | Place | Action on the glass |
| --- | --- | --- |
| 00:00:47–00:01:13 | Mo i Rana | Two taps. Pip clears a patch and spins a snowflake into a calf. It sniffs his mitten, nips the red pom-pom off his hat and trots away. Pip feels his hat, then checks under one boot. |
| 00:24:18–00:24:34 | Saltfjellet | A reindeer outside lifts its head. Pip pats snow into a replacement pom-pom. He tips his cap to the herd. The little snowball rolls off and he follows it out of sight. |
| 01:14:38–01:15:02 | Bodø | Pip traces a silver curve from the frost with his mitten. He steps aside. The lit windows of the train ahead pick up the curve as the frost thins away over the water. |
| 01:55:12–01:55:32 | Svalbard | Pip coaxes a small bear out of a snowflake. It yawns. Pip stifles a yawn of his own and the glass clears. A few seconds later the real cub gives exactly the same yawn. |
| 02:51:28–02:51:56 | North Pole | Santa lifts the red pom-pom from a reindeer’s antler and holds it against the glass. The wool turns to red frost under his palm. Pip lifts it onto his hat. The deer leans in. Both mittens clamp down. |

**Continuity.** Keep the red pom-pom missing from the [first theft](#b32--the-pom-pom-thief) until the platform. The second one is white. Reuse [B32’s loose curl of yarn](motion/source/stolen_wool.py) so we can recognize the original on the antler. Pip always lives in the frost. The snowflake disappears as it branches into an animal, leaving the chest clear. Start with [B17’s nose and mitten contact](motion/B17-the-little-hop.mp4), [B19’s reveal](motion/B19-skybound.mp4) and [B28’s bare hat and sidestep](#b28--the-last-stop-on-the-map). The replacement, bear and reunion still need performance tests.

#### The turn at Bodø

[Try the bend in the route study](route/index.html#curve). The projection uses the window renderer’s lens and direction. With an engine 234 m ahead, 18 m between car centres and a 105° right turn, a 95 m bend brings the centre of the engine into the opening for about 13 seconds. Two coach centres also clear the curtain at the best angle. At 120 m the engine has about five seconds alone. At 160 m it stays hidden. Those radii describe the imaginary track over the sea.

[B28](#b28--the-last-stop-on-the-map) tests the longer train from [B27](#b27--across-the-sound). The engine is 282 m ahead. From this seat the windows themselves form an almost horizontal row. Their reflections make a much deeper curve, low on the glass near the forward curtain.

### What our seat can see

- **The climb.** From Mo i Rana the ground near the line rises from a few metres above sea level to about 680 m on Saltfjellet. The Arctic Circle visitor centre is on our right going north. Hold the view clear of Pip until the marker passes. At [Lønsdal](https://www.banenor.no/en/traffic-and-travel/railway-stations/-l-/lonsdal/) the published station height is 511 m. The terrain grid there gives about 514 m.
- **The descent.** The ground drops close to sea level at Rognan. Much of the broad fjord would be across the aisle on the left. Use a reflection or a motivated glance across the carriage for that view. Keep the right window for the opening toward [Nervatnet](https://stadnamn.kartverket.no/fakta/562905) near Finneid.
- **A place for B24.** Try 00:56:30–00:58:00, between Rognan and Fauske. There are roughly 380 m of open line between [Krykja and Straumnakken](https://orv.banenor.no/strekningsbeskrivelse-for-jernbanenettet/tunneloversikt-og-sarskilte-brannobjekter/banestrekning/nordlandsbanen/). We stretch that glimpse to 556 m of miniature travel, straighten the track and use one eastward view of the mountains. The islands, village, viaduct and landing are invented. No Pip here.
- **The end of the line.** After Fauske the railway swings west, so the view turns north. A second candidate for open water on the right is near Valnesfjord at 01:02:45. [Bodø](https://www.banenor.no/en/traffic-and-travel/railway-stations/-b-/bodo/) is the last real stop. Keep the rhythm of the wheels going as the train follows Pip’s line. The rest of the route on the map is a drawing.

There are roughly 231 km between the railway references for the two stations. At the preview speed of 6.18 m/s, even 73 minutes of uninterrupted motion covers only 27 km. Preserve landmark order and comfortable speed. Shorten the intervening valleys and use a few stretches of forest, rock cuts or tunnels to bridge changes of place. There is no need to run the foreground past the window eight times faster.

### What still needs designing

1. **Choose the views.** Use the route study to select a short list of bends, river openings, tunnel reflections and station approaches. Verify the close view with references before building. A 50 m terrain grid misses trees, buildings, embankments and bridges. Decide whether an occasional glance into the aisle earns the extra carriage work.
2. **Continue up the valley.** Pick up [B33](#b33--all-aboard) at 1:30 with the wheels still rolling. Carry the moonlit river behind stands of spruce and let the trees thin as we climb toward Saltfjellet. Save Pip’s next appearance for the plateau. The [conductor’s lines](#the-conductor) still need recording.
3. **Plan the changes across the night.** Carry one sky clock and a consistent light direction through turns. Set where blue hour fades, snow thins and aurora builds. Reserve the brightest green for the lanterns. Match the sound of the wheels to cuts, stops and open water. Leave space around the five conductor cues.
4. **Review a long stretch.** Play [B27](#b27--across-the-sound) in the background. Check how the turns feel from our seat and listen for knocks that call attention to a repeat. Decide how far apart to space the views of our own train over three hours.

### Route data and credits

The [offline study](route/index.html) pairs the proposed film clock with a sampled railway line. The ground profile has gaps at covered sections. These are terrain estimates and the timing is editorial. The right-window sketch uses a coarser grid than the five ridges at each film viewpoint.

- Contains data under the [Norwegian licence for Open Government Data (NLOD 1.0)](https://data.norge.no/nlod/en/1.0) distributed by Bane NOR SF. We sampled and simplified [Jernbane – Banenettverk](https://kartkatalog.geonorge.no/metadata/uuid/c3da3591-cded-4584-a4b1-bc61b7d1f4f2), Nordland, updated 6 March 2025, and assigned fictional film times.
- Terrain adapted from [DTM 50 – Historisk](https://kartkatalog.geonorge.no/metadata/uuid/e25d0104-0858-4d06-bba8-d154514c11d2) © Kartverket, updated 14 April 2020, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We resampled the relief and smoothed and exaggerated the ridge profiles. Retain both credits with the film.
- The polar map uses simplified coastlines from [Natural Earth](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/), public domain.

Open `route/index.html` directly, keeping the files in that folder together. Select [01:04:40 west of Valnesfjord](route/index.html#t=3880) and try **Look left** to compare the two sides of the line. The play time beside the location opens the corresponding moment in B27. Below the map, **Follow our carriage through the turns** plays the same file at normal speed alongside the model railway. The main map always shows the real railway as far as Bodø.

To regenerate the map, [B24 contours](motion/source/sets/nervatnet.json), [six further B25 views](motion/source/sets/nordland.json), [B26’s wider Fauske panorama](motion/source/sets/horseshoe.json), [B27’s coastal views](motion/source/sets/crossing.json), [Bodø](motion/source/sets/bodo.json) and [the first visit](motion/source/sets/rana.json), install the [survey dependencies](route/source/requirements.txt) in a separate environment, then run `python route/source/survey.py --cache /tmp/npe-route` from the project root. The [builder](route/source/survey.py) checks the downloaded archives against the recorded edition and reads the chapter and Pip tables on this page. Rerun it after updating those tables. Use `python -m unittest discover -s route/source` to check the timetable, profile and viewing direction.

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

Start with the [surveyed ridgelines](#b24--nervatnet) when a view has a real location. Vary trees, weather, lights and sound on different cycles. Give the landmarks, Pip and the arrival unique animation. Render in short sections, match motion at the joins and assemble the film with [FFmpeg](https://www.ffmpeg.org/ffmpeg-all.html).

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

### B34 · North Pole Express

[Watch the short film](motion/North-Pole-Express.mp4) · 6 minutes · 1280 × 720 at 48 fps · [Stereo mix and credits](sound/Source.md#b34--north-pole-express)

The short tells one story from the longer plan. The calf takes Pip’s pom-pom in Mo i Rana. We meet it again on the platform at the North Pole. Use the [short film clock](motion/source/short_route.py) for the times below. The [three-hour route](#the-night-run) keeps its own timing.

| Time | What to watch |
| --- | --- |
| 0:04–1:15 | [All Aboard](#b33--all-aboard) opens on the conductor’s signal. The engine answers. Pip taps the glass at 0:47. Watch his cap at 1:04. |
| 1:28–2:54 | Snow-laden firs cover the move to [Nervatnet](#b27--across-the-sound). Look for the herd on the bank around 2:20. |
| 2:55–3:25 | The window reflects the carriage. Seven paper stars drift into the shape of the Dipper. The first star meets the light on a boat’s mast in Bodø. |
| 3:25–4:40 | In [The Home Shore](#b31--the-home-shore), Pip lays the rails out to sea. The bend brings the mainland back into view before the climb. |
| 4:40–5:14 | A cloud fills the window. Follow the tracks in the snow past the post office and the sleigh. The train comes to rest at the North Pole. |
| 5:18–5:53 | Pip taps again. Santa presses the wool to the window at 5:32. The pom-pom lands at 5:37.5. Watch Pip’s mittens when the calf leans in again. |
| 5:53–6:00 | A last wave gives way to a [foil ticket](motion/source/fare.py) with the route stamped under the train. |

**Through the glass.** [The transitions](motion/source/short_pass.py) keep the window in place. Use the B33 seat for the [arrival](motion/source/polar_window.py). Drive the approach by distance remaining and play the latch rebounds and wheel sounds forwards. Hold the village at the stop. Let the steam, lights, sky and snow keep moving. For the [post elves](motion/source/parcel_post.py), use the shape of the foreground lamp to hide the passing elf behind it.

**One red pom-pom.** The [felt calf](motion/source/sleigh_calf.py) and [Santa](motion/source/santa.py) are articulated Blender miniatures. [Their shared poses](motion/source/reunion.py) give the antler and mitten the same point in space. Project it through the stopped camera and trade the physical yarn for the [frost drawing](motion/source/homecoming.py) at the same pixel. Keep the growing frost, the toss, the catch and the calf’s second attempt together. Save the [B32 timing](#b32--the-pom-pom-thief) for the first visit.

**Check every exposure.** In a long Cycles run, sections of Santa’s beard and buttons went black at 5:36.27. Frames rendered separately still looked right. A fresh process restored the materials. Shorter batches helped, though the calf’s pink ears also lost their colour for a second. Before compositing, [the renderer](motion/source/short_film.py) checks every cast exposure for unlit patches on the opaque felt. With `--engine` supplied it renders any affected frames again with persistent scene data disabled and checks each replacement.

**Sharing.** The [two-pass H.264 export](motion/source/final_print.py) gives extra detail to Pip’s fine lines and the two post elves. The letter seal and the ribbons on the parcels softened in the first compression test. Check those at 5:01–5:06 and watch the light catch the ticket at 5:56. The 99.1 MB file carries the wheel recording and terrain credits in its metadata.

**Playback check.** All 2,292 cast exposures passed the lighting check. The finished MP4 decoded to 17,280 frames with consecutive timestamps, each spanning exactly 1,000 audio samples. Chrome played all six minutes at normal speed with no stalls or dropped frames. The red yarn remained visible at its expected position in every frame between the stop at 5:14 and the ticket dissolve at 5:53.5.

**Rebuild.** [The renderer](motion/source/short_film.py) reads B33, B27 and B31 from `motion/`. Git LFS supplies B33 and B31. [Render B27 locally](#rebuilding-b27) before starting a fresh build. Use B33’s [two Python environments](#b33--all-aboard), Liberation Serif and Sans, and FFmpeg with libx264, zscale and AAC. It needs no new model downloads. Use a fresh work directory for changed sets or camera motion. Keep it to resume interrupted Cycles renders and to reuse the ten lossless reels for a remix.

```sh
python motion/source/short_film.py --work /tmp/npe-short --engine /path/to/blender-python --cache /tmp/npe24/ride/cache --output North-Pole-Express-review.mp4
python -m unittest discover -s motion/source
```

For this print, `--boarding` pointed to B33’s lossless `opening.ffconcat`. The optional `--fjord-motion` and `--flight-motion` read the corresponding B27 and B31 `controls.npz` files for the tunnel reflection. Use `--help` for individual stages. With the same picture and wheel timing, run just `audio finish` to revise the effects.

### B33 · All Aboard

[Watch B33](motion/B33-all-aboard.mp4) · 1280 × 720 at 48 fps · 90 seconds · Approved opening

Keep the departure, the transition from the station to the river and Pip’s first visit together. For a longer cut, continue the carriage motion and wheel recording through 1:30 at 6.18 m/s. Omit the standalone audio fade at the join.

| Time | From the right window |
| --- | --- |
| 0:04 | The conductor cups his hand for the platform call. Watch the lantern light cross the sill. |
| 0:12–0:21 | The train takes up the slack. The latch flicks once. The Mo i Rana sign passes between two little firs. |
| 0:28–0:38 | A red sledge waits by the gate. The church and station clocks both read just before four. The ticket punch clicks as the river opens up. |
| 0:45–1:15 | [Pip’s first visit](#b32--the-pom-pom-thief) plays out on the same pane. The calf steals the pom-pom at 1:04. |
| 1:15–1:30 | Leave the glass clear as the next stand of firs draws near. |

**One seat.** The [station pass](motion/source/booking_hall.py) brings the pilot’s original [buildings](pilot/source/platform_set.py), luggage and [conductor](pilot/source/conductor.py) into the current window. [Use the same camera](motion/source/depot_pass.py) for the platform and the village. The [river road](motion/source/mill_road.py) extends B32’s miniature in both directions. It keeps the right-hand skyline at the first taps. The houses and riverbank are invented. Keep the nearest snow below the sill even when there is water beyond it.

**One departure.** The [distance clock](motion/source/departure.py) follows the pilot from rest at 12.4 seconds through 20 seconds, then eases into 6.18 m/s by 28 seconds. The sky, snow and steam can move while the platform stands still. The curtain cords and our seat respond to the pull and the wheels. At 31 seconds the suspension matches B24. Keep the [three voice cues](#the-conductor) open and use [one pair of taps](sound/Source.md#b33--all-aboard) for the whole opening.

**Station grain.** Use the same Cycles sample count for the still platform and the moving exposures. Starting at 160 and switching to 96 gave a different grain pattern when the render resumed. Check the first frames of travel around 0:12.4 against the held station. The whole platform pass uses 96 samples here.

**Playback check.** The local MP4 played through in Chrome at normal speed without stalls or dropped frames. All 4,320 frames had the expected timestamps. The sky, shore and sill lined up with B32 at seven points during Pip’s visit. The [route map](route/index.html#t=0) opens matching moments throughout the first 90 seconds.

**Rebuild.** Use the [B25 setup](#rebuilding-b25) with OpenEXR 3.5.5 in the [motion environment](motion/source/requirements.txt) and SciPy alongside bpy 5.2.5 in the Blender environment. The [renderer](motion/source/all_aboard.py) can run offline. Reuse B24’s 359 curtain exposures and add 228 for the departure at this size. Keep the cache for the station, conductor, cloth and six lossless sections of the ride. The frost and final mix are separate so the voice recording can be added without rendering the scenery again.

```sh
python motion/source/all_aboard.py --engine /path/to/blender-python --cache /tmp/npe24/ride/cache --output B33-review.mp4
python -m unittest discover -s motion/source
```

### B32 · The Pom-Pom Thief

[Watch B32](motion/B32-the-pom-pom-thief.mp4) · 1280 × 720 at 48 fps · 30 seconds · Working reference for Pip’s first visit

Keep the bow, the calf’s glance toward our seat and the two pats. Leave the 3.6 seconds between the pluck and the first pat so the audience can spot the theft before Pip does.

- **0:02–0:13** · Two taps, a patch of frost and a snowflake above the mitten. The calf forms on all fours.
- **0:14–0:19** · The calf tests the ice, hops across and nuzzles the mitten. Pip closes his eyes to take a bow. The red wool comes loose at 0:19.
- **0:20–0:28** · The calf turns toward our seat and trots off along the frost. Pip pats the bare seam twice, looks under his boot and fades back into the pane.

**How the trick works.** The [B17 takes](motion/wan/) supplied the hop and mitten timing. [Pip](motion/source/little_bow.py) stays on the same articulated drawing through the nuzzle and bow. The [calf](motion/source/turn_and_trot.py) follows the moving seam with its mouth. At the bite, the [wool](motion/source/stolen_wool.py) changes from following the hat to following the lip. A short strand stretches and curls back. Its swing follows the calf through the [turn](motion/source/calf_turn.py). Keep the red tuft on the same frame as its owner. Draw fast gestures at 48 fps and hold quieter poses for two frames. The [frost pass](motion/source/theft.py) uses the same eye movement as the window.

**Place in the film.** The clip covers 00:00:45–00:01:15, with two seconds on either side of [the first visit](route/index.html#pip-1). The [five ridges](motion/source/sets/rana.json) use the right-hand view near rail km 499.703. The [miniature](motion/source/rana.py) holds the heading at the taps and invents the riverbank and houses. Leave dark firs behind the antlers as they grow. The [carriage and sound](sound/Source.md#b32--the-pom-pom-thief) come from the steady ride. [B33](#b33--all-aboard) brings the departure up to that speed before the river.

Use the [B25 setup](#rebuilding-b25). The [renderer](motion/source/first_visit.py) can reuse B24’s curtain exposures and caches the river before adding the characters. The drawing and sound passes run locally without a new model generation.

```sh
python motion/source/first_visit.py --engine /path/to/blender-python --cache /tmp/npe24/ride/cache --output B32-review.mp4
python -m unittest discover -s motion/source
```

### B31 · The Home Shore

[Watch B31](motion/B31-the-home-shore.mp4) · 1280 × 720 at 48 fps · 1 minute 20 seconds · Approved reference for the sea crossing

Keep the sparks running out of sight, the open horizon offshore and the view back to the station. Use the climb through cloud as a movement reference. This test brings the climb forward to Bodø. Its timing in the [full crossing](#a-possible-flight-over-the-sea) is still open.

The right window faces northwest as we leave Bodø. Then our coach turns north and we look east across the harbor. [B30](#b30--above-the-clouds) had a pier and a landing but no ground beneath the approach. Its minimum ridge height also filled in the gaps between the headlands.

- **0:00–0:18** · Find the footbridge beside the red warehouses. As they slide away, the light runs out over an open horizon between the headlands.
- **0:28–0:46** · The warehouses come back from the right. At 0:38 look beyond the sailboat to the empty platform. The track in front of it passes through the spot where we started.
- **0:52–1:16** · The lighthouse passes between us and the mainland. The clock tower, fishing boat and town are still in their original places when the clouds part.

**How to repeat it.** Keep B30’s carriage, performance, track and [sound](sound/Source.md#b30--above-the-clouds). The [Bodø survey](motion/source/sets/bodo.json) gives the directions of the distant ridges. The [near coast](motion/source/home_shore.py) is an invented miniature. Anchor the buildings and firs to the final snow mesh. Run the [shore checks](motion/source/test_home_shore.py) against the actual rails and finished mountain surfaces. On the longer trip, let land recede on its own bearing until only sea and sky remain offshore.

Use the [B25 setup](#rebuilding-b25) and an OpenGL 4.3 driver for the clouds. With all 475 curtain exposures cached, the RTX 3060 system took just over 12 minutes to render, mix and encode B31.

```sh
python motion/source/last_stop.py --edition B31 --samples 96 --engine /path/to/blender-python --cache /tmp/npe25/cache --output B31-review.mp4
python -m unittest discover -s motion/source
```

### B30 · Above the Clouds

[Watch B30](motion/B30-above-the-clouds.mp4) · 1280 × 720 at 48 fps · 1 minute 20 seconds · First climbing test

This study brings the climb forward to Bodø so we can see both ends of the same train take the incline in one shot. The [full route](#a-possible-flight-over-the-sea) still leaves room for Lofoten and the whale before the climb.

- **0:10.50–0:14.5** · Pip’s flake hits the last timber. The rails open at an angle and settle flat. Two sparks accelerate away, leaving a few grains of ice behind. By the right curtain the sparks are about 480 m beyond the pier and the engine center is only 20 m across.
- **0:12–0:44** · Follow the green engine uphill, then look back at the same red houses from the other side. Listen for the wooden deck under our own wheels at 0:33.6. Our coach reaches the end of the pier at 0:43.6.
- **0:54–1:20** · The lighthouse drops below eye level. The compartment comes into view in the glass around 1:04. Above the cloud, the little fishing boat reappears through a gap. The train reaches about 40 km/h.

**How to repeat it.** Keep [B29’s performance](#b29--the-starlight-rails) and time the two tips independently of the wheels. Use [one climbing track](motion/source/ascent.py) for the rolling stock, the view and the [sound](sound/Source.md#b30--above-the-clouds). Both bogies determine each car’s height and pitch. The 12.4° grade is deliberate miniature exaggeration. [Build and light the clouds](motion/source/sea_mist.comp) once in world space. [Trace through them](motion/source/clouds.glsl) to the scenery and the horizon separately so the lighthouse can stay clear against a cloudy sky.

Use the [B25 setup](#rebuilding-b25) and reuse its curtain cache. The new bank requires OpenGL 4.3 compute shaders. With all 475 curtain exposures cached, the 720p render, sound and encode took about 6½ minutes on the RTX 3060 system. [The motion tests](motion/source/test_ascent.py) check the spark exit, track clearance, wheel timing and height of the train.

```sh
python motion/source/last_stop.py --edition B30 --samples 96 --engine /path/to/blender-python --cache /tmp/npe25/cache --output B30-review.mp4
python -m unittest discover -s motion/source
```

### B29 · The Starlight Rails

[Watch B29](motion/B29-the-starlight-rails.mp4) · 1280 × 720 at 48 fps · 24 seconds · Original test of the two rails

Watch Pip draw the rails from 0:08. At 0:10.50 his snowflake reaches the pier. Two sparks run ahead of the engine. As the rails roll into place, look for the cross ties between them. From 0:13 to 0:17 the coach lights in the water take over from the frost.

**The flight from the glass.** The first pass kept the star and its trail too large and lit the pier early. At 0:09.50 the tip of the drawing now curls off the pane into the set. As the depth increases from 1.06 to 198 metres, the snowflake shrinks in perspective and the trail narrows. Keep just a pinpoint of light visible when the arms are too small to see. Wait for contact before splitting the light across the first metre of track.

**What changed.** [B28](#b28--the-last-stop-on-the-map) looked slow and the track read as one silver line. From our nearly level seat the two running surfaces project about a fifth of a pixel apart at 720p. [Pip’s drawing](motion/source/silver_curve.py) shows the pair in perspective. Outside, the forming ice briefly opens toward the window, then levels out. The [finished track](motion/source/quayside.py) has steel rail heads, dark webs, wooden ties and little brass ends. The spacing and thickness are exaggerated for this distance.

**Pace.** Keep the boats and houses at the old pace. The [wheel recording](sound/Source.md#b29--the-starlight-rails) drives a rise from about 22 to 32 km/h (14 to 20 mph) over the water. The [engine and our seat](motion/source/bodo.py) follow B28’s bend. The engine center clears the last pile at 0:12.01, the reflections reach the end of the drawing about two seconds earlier than in B28, and our coach center would cross at 0:43.51, beyond the cut. The [proposed flight](#a-possible-flight-over-the-sea) would come later.

Use the [B25 setup](#rebuilding-b25). The two editions have separate clean harbor renders. The faster run reuses the original B24 curtain library and adds poses for the new wheel impacts.

```sh
python motion/source/last_stop.py --edition B29 --samples 96 --engine /path/to/blender-python --cache /tmp/npe25/cache --output B29-review.mp4
python -m unittest discover -s motion/source
```

### B28 · The Last Stop on the Map

[Watch B28](motion/B28-the-last-stop-on-the-map.mp4) · 1280 × 720 at 48 fps · 24 seconds · Original crossing

At [01:14:38](route/index.html#pip-3) the last fishing boats pass the window. Watch the snowflake leave Pip’s mitten at 0:07. It draws a silver curve and lifts off the glass. At 0:10.50 it touches the end of the pier just ahead of the snowplow. Watch the windows reflected in the water from 0:12 to 0:19. Can you tell where the frost ends and the reflections take over?

**Track and scenery.** The [Bodø survey](motion/source/sets/bodo.json) supplies the approach bearing and five ridges from the last railway point at km 728.75. The [harbor](motion/source/quayside.py), pier and onward track are inventions. The boats rock around their own keels. The sky and its broken reflection share a bearing. The lighthouse stands far enough to the right to keep Pip’s face against open water.

The [bend](motion/source/bodo.py) turns 112.5° toward grid north, with a 100 m radius and a 44 m transition at either end. Each vehicle follows its two bogies. The engine center passes the last pile at 0:12.18. The model puts the center of our coach there at 0:56.95, well after the cut. For a longer take, keep this line and extend the scenery, moving train, star rails and wheel recording through the carriage crossing. The conductor’s next call is at [01:16:00](#011600-leaving-the-harbor).

**Pip and the light.** The [new performance](motion/source/pip_harbour.py) uses the articulated part of B17, with the pom-pom removed. One boot stays planted during his sidestep. Pip moves at 24 fps, with an exposure on every frame during the cast. [The seed](motion/source/silver_curve.py) takes its starting position and velocity from the moving mitten. The frost stays fixed to the pane while the reflected windows travel along it. The leading coach and then the cab determine where the ice thins. [The sound notes](sound/Source.md#b28--the-last-stop-on-the-map) cover the cast and crossing.

#### Rebuilding B28

Use the [B25 setup](#rebuilding-b25) and a fresh output path. [The renderer](motion/source/last_stop.py) reuses the 720p curtain exposures and saves a clean harbor pass so changes to the performance or glass tones can reuse it. On the RTX 3060 with the curtains cached, a full review render took about two minutes. No new model inference is needed.

```sh
python motion/source/last_stop.py --engine /path/to/blender-python --cache /tmp/npe25/cache --output B28-review.mp4
python -m unittest discover -s motion/source
```

### B27 · Across the sound

[Rebuild B27 locally](#rebuilding-b27) · 1920 × 1080 at 48 fps · 10 minutes · For review

**What changed.** In B26 the engine and carriage shared a track within each set, but the track ended too soon. At the trestle we followed the full 119° bend, then a change of set reset the direction by 77° inside the tunnel. At the coast we completed just 46° of a 124° bend before leaving that set. The stronger rocking also drew too much attention. B27 restores the camera and latch movement from B25 and keeps the painted tunnels, paper stars and smaller fox.

| Elapsed | What to follow |
| --- | --- |
| 1:06–1:11 | As the foreground trees pass, the red house across the water comes into view. Follow the light under the gable. It should stay in view from 1:08 through 1:11. |
| [3:35–3:50](route/index.html#trestle) | Our locomotive crosses the timber trestle. The chimney reaches the tunnel at 3:46. Watch for the red barn again as we round the valley. |
| 4:06–4:20 | Our window passes under the first snow shelter and then the second. Look up at the planks and iron ties. |
| 4:20–4:50 | The train eases left. We reach the lanterns at 4:33, about 47 seconds after the engine. The curve continues into the trees. |
| 6:04–6:14 | The path lamp lights a small snowy point below Valnesfjord station. Follow the white birch past the fishing boat. |
| [7:04–7:18](route/index.html#viaduct) | The engine appears over the water. Follow the plume as the nearer coaches hide the boiler. The chimney reaches the green portal at 7:14. |
| 7:27–8:10 | We pass the low rail on the stone arches and see the other side of the lighthouse island. The train turns left, enters the portal at 7:59.5 and comes back onto the surveyed bearing by the fox. |

**Track and timing.** Lay a [single centreline](motion/source/alignment.py) through all seven sets. Measure distance along it using the wheel clock. Take each car’s heading from the line between its two bogies and put the eye 94 cm to the right of our carriage centre. Three more coaches bring the engine to 282 m ahead along the track. Each right bend turns 102° with 36 m transitions into and out of the circular arc. The valley radius is 100 m, the coastal radius 96 m. Peak turn rates fall from 4.33°/s and 4.84°/s to 3.50°/s and 3.79°/s.

**Return curves.** Turn back 47.6° and 69.3° to match the surveyed direction at the next viewpoint. Both corrections begin in the open. The coastal tunnel moves from 7:27.25 to 7:59.5, using part of the wooded approach to the fox for the crossing. The [sound](sound/Source.md#b27--across-the-sound) moves with the tunnel. Position, heading and turning speed carry across all six scenery changes.

**Limits of the model.** The film compresses 34.2 km of railway into 3.61 km of track. The window points within 0.04° of the chosen survey bearing at each of the seven reference times. The track between those views, including the bridges, is invented. We match the direction at those points. We do not reproduce the precise ground position, track grade, banking or forces between cars.

**Close timber.** In the [snow shelters](motion/source/timber.py), use one post between bays, eased edges, diagonal braces, dark iron straps and small brass fastenings. Run the grain along each piece, including the braces. Break up the roof snow along the eaves. Check the roofs from the approach and the undersides from the bridge. Finish the back of the [barn](motion/source/countryside.py) and the sides of the [island houses](motion/source/harbour.py) that come into view as we turn.

**Bridge lamps.** Keep the two markers low on the green rail so they pass below the island. Use the lamps on the portal itself at the far end. B26’s separate [abutment lantern](motion/source/ravine.py) passed within three metres of the glass and caused a brief flash at 7:59.7 when we extended the crossing.

**Trees at the water’s edge.** At 1:09 two spruces crossed the red house in midair. The [original woodland](motion/source/winter_line.py) still used the height of the meadow after the bay was cut. Plant on the [finished bank](motion/source/coastal.py) and skip positions under water. This removed three trees and lowered thirteen without moving the rest of the grove. At 6:07 the slope below the station now carries the birch and path lamp. The [ground check](motion/source/test_woodland.py) compares trunks and freestanding path lamps against the snow triangles on all seven sets. Rebuilding B24–B26 also picks up the shared shoreline fixes. The earlier movies retain their original scenery.

**Stones along the verge.** Check the small pebbles beside the larger boulders at 2:04 and 9:36. A cluster can straddle a drop in the snow. Keep stones that rest against a neighbour in place. [Settle each loose stone](motion/source/snowscape.py) into the slope under its own centre and move its snow cap by the same amount. The same ground check follows the contact between stones down to the snow or water.

**Looking into the tunnel.** At 7:05 the track has already curved away behind the green arch. Leave the [ground under the hill](motion/source/snowsheds.py) free of trees and plant the spruces on the snowy surface. Trees well clear of the rails on the lower mesh showed through the opening in the first render. Check the empty arch, the headlight and the strip above the passing coaches up to 7:19.

**Picture checks.** The B25 camera and latch controls matched on all 28,800 frames. In the finished film the sill rose and fell a median of 0.93 pixels per two-second interval, down from 12.7 in B26. To check the turns against the picture, project the locomotive’s near marker light from the [moving diagram](route/index.html#trestle). Across more than 940 frames where the light could be isolated, its measured position stayed within 1.5 pixels of that prediction. Watch the barn and the lighthouse to judge the turn after the engine disappears.

**Playback.** Chrome played the ten minutes at normal speed without stalls or dropped frames. All 103 joins passed inspection. Both diagrams stayed in sync through the return turns. The [sound checks](sound/Source.md#b27--across-the-sound) cover timing and levels. Judge the balance of the engine and wheels by ear on speakers.

#### Rebuilding B27

Use the [B25 setup](#rebuilding-b25) with the same local performances and a fresh output path. Reuse the B26 curtain exposures at the same resolution. After a track or timing change, run the [model exporter](route/source/model.py) in the motion environment to refresh the moving diagrams. The [alignment tests](motion/source/test_alignment.py) compare the diagram to both ends of the train throughout each pass.

```sh
python route/source/model.py
python -m unittest discover -s motion/source
python motion/source/through.py --edition B27 --width 1920 --samples 56 --engine /path/to/blender-python --cache /tmp/npe27/cache --output motion/B27-across-the-sound.mp4
```

**Render budget.** With 2,113 curtain exposures already cached, the first full B27 render on the RTX 3060 took 1 hour 22 minutes 56 seconds, including 3 minutes 10 seconds for the encode. The 104 lossless sections took 49.86 GiB, the shared curtains 12.36 GiB and the MP4 2.21 GiB. Keep extra space for replacement sections and the previous movie until the new cut passes playback.

### B26 · Around the bend

[Rebuild B26 locally](#rebuilding-b26) · 1920 × 1080 at 48 fps · 10 minutes · Stronger rocking and first train bends

**Listen and watch from the seat.** Start at [00:56:30 on the film clock](route/index.html#b26). Try the opening minute and then leave the ride on through the forest. The main question is how the rise and fall feels over time. The cocoa, sill and curtains move together in the near view. The mountains stay much steadier. The seven paper stars keep [B25’s choreography](#b25--the-paper-stars).

| Elapsed | What to look for |
| --- | --- |
| 1:54–1:58 | Painted sleigh, presents and two reindeer on the boards. |
| 3:44–3:57 | The green engine crosses the timber trestle, trails steam and enters the mountain. The lit coaches follow. |
| 4:06–4:36 | Pass the two wooden shelters, cross the deck and reach the same portal at 4:33. The compass rose from the tender returns as a painted winter rose. |
| 5:43 | Watch the near and far edges of an opening pass in front of the islands. Look for a bronze diamond in each pier. |
| 6:40–6:43 | A painted humpback and calf swim toward a striped lighthouse. The lighthouse reappears on the coast. |
| 7:12–7:27 | See the engine again on stone arches over the water. The last two short tunnels have riveted ribs and ice. |
| 7:30 | Check the upper edge of the pane on leaving the tunnel. Only the corner frost should travel with the cabin. |
| 8:10 | The same felt fox looks up from a much smaller hollow beside a young spruce. |

**The ride.** The [suspension](motion/source/suspension.py) follows an uneven rail profile by distance. A second spring lets the rider settle into the seat. Keep both running through the scene changes. The [extra rows of knitting](motion/source/sets/headroom.png) keep the top corners covered at the highest rise. Keep the [latch and distant exhaust](sound/Source.md#b26--around-the-bend) separate from the wheel impacts.

**Comparing the movement.** Try the strong rise at 0:46 and the gentler stretch at 2:14. Tracking the two screws beside the latch in the finished files gives a typical low-to-high movement of 12.7 pixels in B26 and 0.8 in B25 at the same 1080p viewing size. These are medians across 300 two-second intervals. The median time between rises is 1.02 seconds. Over the opening lake the moon moves vertically about a fifth as much as the sill.

**The view ahead.** The [two right turns](motion/source/bends.py) are inventions on the miniature railway. The route study still shows the surveyed alignment. The first arc turns 119° at an 81 m radius. The second uses a 74.5 m radius and continues out of view under cover. The [engine, tender and coaches](motion/source/engine.py) each ride on two bogies on our own line. Turn the seat with the coach, keep the [bridges](motion/source/ravine.py) and [snow shelters](motion/source/snowsheds.py) fixed and release the steam at the position of the chimney at each puff. The first bend needs a wider sweep of terrain from the same point near Fauske. Use the periodic version of the [Mo i Rana wavelets](pilot/source/firmament.py) so the water joins cleanly across the second turn.

**Scale and focus.** B25’s curled fox was over six metres across in the model. Keep the [original take](motion/source/performances/Fox25.mkv) and test the new 1.65 m silhouette including the brush, about 35 m from the seat. The row of stationary lights at the top came from sky caught in the original frost mask. Check that [mask](motion/source/fjord.frag) against dark walls. The old gallery softened the whole edge of each pier. The [stone arches](motion/source/gallery.glsl) now have a front, a return and a far edge, with movement integrated over the shutter. Give short bores a local material or a [painting](motion/source/panels.py). Leave room for the reflection in the long one.

**Playback check.** The ten minutes played in Chrome at normal speed without stalls or dropped frames. All 28,800 frame times and 103 joins passed inspection. Near the middle of the window at 5:43.5, the bronze diamond moves about 22 pixels per frame. Expect about 11 pixels of horizontal travel during the 1/96-second exposure. Check the rocking and the speed of the arches on a TV before settling on the final amount.

#### Rebuilding B26

Use the [B25 setup](#rebuilding-b25) and the same local performance files. Choose a fresh output name. The cache holds 2,113 Cycles exposures for 12,290 curtain poses and 104 lossless sections. Reuse it to resume an interrupted render.

```sh
python motion/source/through.py --edition B26 --width 1920 --samples 56 --engine /path/to/blender-python --cache /tmp/npe26/cache --output motion/B26-around-the-bend.mp4
```

For a quicker motion check use `--width 960`. To change the static top of the fabric, use `/path/to/blender-python motion/source/headroom.py --output /tmp/top-review.png`. Review it at the high point of the sway before replacing the saved strip.

#### B26 render budget

With the curtains ready, the 12 GB RTX 3060 took **1 hour 29 minutes 55 seconds** for the ten-minute cut. That includes 84 minutes 54 seconds for the picture and 3 minutes 42 seconds for the final encode. Preparing the curtains separately took 78 minutes 35 seconds, with 860 of the 2,113 exposures reused.

Allow 60.49 GiB for the lossless sections, 12.36 GiB for the reusable curtain library and 2.52 GiB for the MP4. At this pace, three hours of similar scenery would take about 27 hours once the artwork and curtains are ready. Work in short stretches and verify each export before clearing its lossless sections.

### B25 · The paper stars

[Watch the first ten-minute cut](motion/B25-the-paper-stars.mp4) · 1280 × 720 at 48 fps · Paper stars retained in B26

The ride starts at [00:56:30 on the film clock](route/index.html#b25) and ends near Oteråga at 01:06:30. It falls between Pip’s second and third visits. The only sound is the [moving carriage](sound/Source.md#b25--the-paper-stars).

| Elapsed | From our seat |
| --- | --- |
| 0:00–1:30 | The approved Nervatnet route. Watch the village, viaduct and reindeer move at different speeds. |
| 1:30–3:00 | A two-masted boat rides at anchor. The train eases past the Fauske clock at 2:30. Two snowmen share one scarf. |
| 3:00–5:12 | A red barn gives way to woods. Small lamps lead uphill to a timber chapel, then the gallery arches close in. |
| 5:12–5:46 | The glass mirrors the seats across the aisle. Seven folded lamps lift from their strings. Look for their pattern in the sky on the way out. |
| 5:46–7:30 | An island settlement, Valnesfjord at 6:15, then a lighthouse at 7:01. The moon returns as the track turns. |
| 7:30–9:10 | At 8:10 the fox wakes. A shooting star passes above the snowfield before the copper observatory appears. |
| 9:10–10:00 | Light catches the paddles of the waterwheel at 9:31. A stone footbridge marks the way back into the trees. |

**How it moves.** The [camera path](motion/source/rails.py) covers 3.61 km of miniature track. Its speed follows the wheel rhythm from 4.84 to 6.41 m/s. The map spans about 34 km of railway. Seven sampled right-window views supply the distant ridges. The bends are gentler, and the [foreground sets](motion/source/route_sets.py), buildings and tunnel lengths are inventions. Six changes of scenery take place behind solid walls. The sound, snow, suspension and stars keep running across the joins.

**Reflections.** A [Cycles model](motion/source/compartment.py) supplies the view back through the glass. The seats and luggage stay in the [saved reflection](motion/source/sets/compartment.png). The [folded paper lamps](motion/source/night.py) have separate geometry, so they can swing, turn edge-on and rise. The [window shader](motion/source/passage.glsl) brings up the reflection over dark masonry. Keep the direct view clear of hanging decorations.

**The fox.** The [felt puppet](mockups/Fox25-waking.png) uses the [herd’s wool and rim light](mockups/Prompts.md#fox25--a-light-sleeper). Local Wan 2.2 supplied the [original performance](motion/wan/Fox25-3f311dfa08518828.mkv). [The key and timing](motion/source/fox.py) use the B20 approach with RIFE at 24 fps. The train passes a fixed spot 41 m from the window. There is no tracking or zoom to hold the fox on screen.

**Playback check.** The local MP4 played through in Chrome at normal speed with no stalls or dropped frames. All 28,800 frame times and 103 joins were checked. At 5:38–5:41 the last reflected lamps fade across the dark pillars. Check that transition again on a TV.

#### Rebuilding B25

Use the [B22 environments](#rebuilding-b22) and FFmpeg. A standard rebuild uses the saved contours, reflection and [fox performance](motion/source/performances/Fox25.mkv) and can run offline.

```sh
python motion/source/through.py --engine /path/to/blender-python --cache /tmp/npe25/cache --output B25-review.mp4
```

In this container the executables are `/tmp/npe25/run` and `/tmp/npe-pilot/bl`. Choose a fresh output name. Keep the cache to resume after an interruption. The [renderer](motion/source/through.py) starts with B24’s 359 curtain poses and expands the library to 987 Cycles exposures for 9,464 motion keys at this size. It saves 104 lossless sections of up to six seconds and encodes them against the uninterrupted master.

To change the reflection, run `/path/to/blender-python motion/source/compartment.py --samples 128 --width 2304 --cpu --output /tmp/compartment.png`. For a new fox performance, use the [model cache](#how-to-reuse-a-performance) and `python motion/source/render.py Fox25`. To retime the selected take, use `python motion/source/fox.py --bake /tmp/Fox25.mkv`. Review replacements before changing either saved asset.

#### B25 render budget

On the 12 GB RTX 3060, the ten-minute review took **46 minutes 17 seconds** with the curtain library ready. That includes 43 minutes 33 seconds for the 28,800 frames and 1 minute 33 seconds for the final encode. The lossless sections occupied 24.96 GiB, the curtain library 5.77 GiB and the finished MP4 1.26 GiB.

One second of film at 48 fps, with 56 samples per frame and the set already loaded, took the following times. The last column gives the range of lossless storage per second across the three views.

| Frame size | Fauske at 2:30 | Forest at 4:00 | Water at 6:53 | Working storage |
| --- | ---: | ---: | ---: | ---: |
| 1280 × 720 | 4.25 s | 7.57 s | 2.22 s | 35–53 MiB |
| 1920 × 1080 | 5.74 s | 9.25 s | 2.60 s | 75–108 MiB |
| 3840 × 2160 | 13.39 s | 18.46 s | 4.34 s | 245–358 MiB |

These short tests reused the 720p curtain motion keys. Applying the same screen-space tolerance at 1080p calls for 2,113 Cycles exposures across the ride, and 4K calls for 5,989. At 1080p the station lettering and trees gain definition. At 4K the biggest change is in the yarn and tassels. Try 1080p on a TV before committing to the extra work.

At B25’s average rate, three hours of similar scenery at 720p would take about 13 hours of picture rendering and 449 GiB if all the lossless sections were kept. Allow separately for curtain renders, new performances, revisions and encoding. Work in stretches, then check and archive each one before clearing its temporary files.

### B24 · Nervatnet

[Play the 90-second ride](motion/B24-nervatnet.mp4) · 1280 × 720 at 48 fps · Approved

One continuous ride through [the proposed opening near Finneid](route/index.html#b24). Listen for the B23 latch as the clock tower comes alongside at **0:16**. The viaduct passes at **0:34** and the [B20 herd](motion/source/performances/Herd20.mkv) at **0:53**. Follow the fence through the trees at **1:00–1:08**. Two packages wait on a red sled at the lantern landing at **1:18**. The final seconds return to the woods. The [mix](sound/Source.md#b24-at-nervatnet) has no speech or music.

- [The set](motion/source/nervatnet.py) continues the B21 village around a wooded point. The train moves 556.2 m at 6.18 m/s. One camera, sky and snow clock run through the old cutoff at 60 s. Brightness, weather and the straight track belong to this test. The full journey still needs lighting tied to the route and time of night.
- [The survey](route/source/survey.py) samples the right-hand view near railway reference 669.98. It traces five bands of terrain with typical depths of 2.83, 3.90, 6.55, 9.40 and 14.55 km. The renderer raises and softens the profiles for the felt relief, aiming the miniature at the sampled view halfway through the shot. Keep the [data credits](#route-data-and-credits) with any release.
- [The curtain library](motion/source/fabric_library.py) matches both simulated panels at once. The 1,497 key poses use 359 lit Cycles renders. The largest estimated difference at the tracked points is 0.07 pixel at keys and 0.09 pixel between keys at this size. These figures describe the motion controls. In a separate check, the first minute needed 300 poses. Using those as a starting point, the next 30 seconds needed 74 additional poses. Planning the whole passage at once saved another 15.

#### Rebuilding B24

Use the B22 motion and Blender environments and supply FFmpeg. The saved contours and reindeer take are included. Rebuilding the picture requires no map download, model inference or paid service.

```sh
python motion/source/onward.py --engine /path/to/blender-python --cache /tmp/npe24/ride/cache --output B24-review.mp4
```

In the current container the Python executables are `/tmp/npe-frost/run` and `/tmp/npe-pilot/bl`. Keep the same cache to resume. Blender saves each completed pose. The [ride renderer](motion/source/onward.py) saves 15 lossless six-second sections and joins them on the original frame clock. It writes the MP4 to a fresh path. For timing and materials, use the default 1/96-second shutter and 56 samples.

With the curtain poses ready, B24 took about 6.2 seconds per second of picture at 720p and 3.45 GiB for the 15 lossless sections. See the [B25 render budget](#b25-render-budget) for a longer ride with more varied scenery.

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
