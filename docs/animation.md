# Animation guidance

[Project index](../README.md) · [Production defaults](../North%20Pole%20Express.md#start-here-before-making-a-shot) · [Model pricing](model-pricing.md)

These are ideas to try on a short shot. Record the results in the [production notes](../North%20Pole%20Express.md#test-notes-for-production) once we’ve reviewed the clip.

## Lessons from other animators

[Donald Jewkes’s music video](https://x.com/donaldjewkes/status/2102801274173587569) has a lovely trick at about 0:09. The singer’s orange, petal-shaped hair becomes a tiny flower face riding a graph. Around 2:19, the flower returns as a pencil drawing. A child could recognize that shape even with the sound off.

**An idea for Saltfjellet.** Give the frost calf a signature gesture. One forehoof tests the ice, a small pause, then a hop. At the Arctic Circle a felt calf outside tests the snow with the same hoof and repeats the pause and hop. Let the train carry us past without a cut or a sound cue. See if the family spots the connection.

Jewkes gave Claude the track, references and an earlier project. His [spoken brief](https://x.com/donaldjewkes/status/2102801469976248500) ([readable transcript](https://postcutoff.com/p/x-donaldjewkes-2102801469976248500/)) proposed character and set images through fal, Seedance 2.5 for movement, then JavaScript drawings over the footage. He asked for space in the composition for later layers and repeated checks of the whole edit and individual frames. The brief leaves the final mix of techniques open. Jewkes reported [12 hours of Claude work](https://x.com/donaldjewkes/status/2102801274173587569) and [about $75 in fal credits](https://x.com/donaldjewkes/status/2102876404379787405) in addition to Claude usage.

The public [PDoomVideo source](https://github.com/JohnHeibel/PDoomVideo) belongs to **John Heibel’s earlier version**. Its storyboard, shared character code and nine chapters drive p5.js and p5.brush. [Heibel’s animation guide](https://github.com/JohnHeibel/ClaudeAnimationBase/blob/main/ANIMATION_GUIDE.md) gives the eyes a head start, lets clothing settle last and leaves time to understand a gesture. For Pip, try a glance at the hoof, a small lift of the chin as the calf jumps, then a single bob of the pom-pom as he settles.

## A five-second acting test for Pip and the calf

1. **Start at 10 seconds in [B17](../motion/B17-the-little-hop.mp4).** The calf already uses a version of this technique. Wan supplied the shoulder and hip motion. [Our drawing](../motion/source/frost_calf.py) keeps the legs the same length and plants each hoof separately. Compare the [raw calf](../motion/wan/Calf17-7559f2359e187676.mkv) with the finished hop. [Nathaniel Seymour’s animal animation lesson](https://www.youtube.com/watch?v=sblHIINli44) shows how to check planted feet and body arcs pose by pose.
2. **Give the touch its own moment.** In B17, Pip is already grinning as the calf gathers around 12.5 s. Try saving the widest smile for just after the nose meets his mitten around 14.15 s. Use [Pip’s take](../motion/wan/Pip17-58beb26980ea8fce.mkv) for timing. Keep the hand target tied to [the retimed performance](../motion/source/pip_performance.py). Keep the space between their faces over dark water, clear of the moon’s reflection.
3. **Check the result twice.** Compare the standing pose at 10.5 s, flight at 13 s, landing at 13.3 s and contact at 14.15 s against B17. Run [the contact tests](../motion/source/test_frost.py). Then play the whole five seconds at 48 fps in the window. Can you tell what made Pip smile? Share only the short clip for review.

This applies [Anthropic’s advice on giving an agent a visible check](https://code.claude.com/docs/en/best-practices#give-claude-a-check-to-run). The team behind [Ghost in the Machine](https://github.com/Derivative-Work/ghost-in-the-machine/blob/main/docs/handoff.md) compared finished shots with the approved rough cut at matching points. Use that same check when moving from a short test to a minute.

For the long ride, [Cozy Ambience World’s three-hour workflow](https://www.youtube.com/watch?v=lmz3uZ8hihk) includes checking the exported file for audible seams and drift. Let the carriage sound cross picture joins. Listen across each join with the screen off, then check that the wheels still follow the train as it slows into the station.

## Prompting a new performance

Reuse the character image selected for the shot and repeat the few details that define it, following [OpenAI’s character reference example](https://developers.openai.com/api/docs/guides/image-prompting#keep-a-character-consistent). For Pip, keep the folded beanie, single scarf tail and boots joined to his trousers. Match the pom-pom to [his place in the story](../North%20Pole%20Express.md#pips-five-visits). The original red one goes missing for most of the ride. Change one pose at a time.

For motion, [Alibaba’s Wan guide](https://www.alibabacloud.com/help/en/model-studio/text-to-video-prompt) puts the action and camera direction first. [OpenAI’s archived video prompting guide](https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide) suggests breaking one action into timed beats. Try this with the same standing calf image on each model.

> Fixed camera, full body in profile. The calf stands still for a beat, dips its shoulders and makes one small hop to the left. The front hooves land just before the hind hooves. It absorbs the landing and stands quietly.

Leave the snowflake, reveal and nose touch to the window renderer. [OpenRouter’s dog-and-frisbee test](https://openrouter.ai/blog/insights/ai-video-generation-api-pricing/) found awkward contact even when Wan 3.0 completed the catch. Judge a take by the weight of the hop and the cleanup it needs.
