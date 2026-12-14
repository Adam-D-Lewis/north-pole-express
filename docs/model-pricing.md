# External model prices

[Project index](../README.md) · [Production defaults](../North%20Pole%20Express.md#start-here-before-making-a-shot) · [Animation guidance](animation.md)

**Checked 14 December 2026 · USD.** These are estimates for individual generations. Recheck [OpenRouter’s video catalog](https://openrouter.ai/api/v1/videos/models) and the provider’s offer before spending. The catalog did not list Wan 2.2. Our local RTX 3060 setup costs electricity and machine time with no per-clip fee.

## Image to video

One still as input, 720p, five seconds per attempt. Select 720p explicitly for Wan 3.0 and Prime, which default to 1080p. Prices include the advertised Wan discounts. The last column uses the regular rates.

| Model and provider | Per second | 5 s | 100 takes | 5 s at list price |
| --- | ---: | ---: | ---: | ---: |
| [Wan 2.2 A14B on fal](https://fal.ai/models/fal-ai/wan/v2.2-a14b/image-to-video) | $0.08 | $0.40 | $40 | $0.40 |
| [Mischief 1 on OpenRouter](https://openrouter.ai/tbc/mischief-1) | $0.01 | $0.05 | $5 | $0.05 |
| [Wan 3.0 on OpenRouter](https://openrouter.ai/alibaba/wan-3.0) · 40% off | $0.06 | $0.30 | $30 | $0.50 |
| [Wan 3.0 Prime on OpenRouter](https://openrouter.ai/alibaba/wan-3.0-prime) · 30% off | $0.098 | $0.49 | $49 | $0.70 |
| [Seedance 2.5 on OpenRouter](https://openrouter.ai/bytedance/seedance-2.5) | ~$0.23112 | ~$1.16 | ~$115.56 | ~$1.16 |

The [Seedance estimate](https://openrouter.ai/blog/insights/seedance-2-5-review/) uses 1280 × 720 at 24 fps and $0.0000107 per video token. Totals use unrounded rates. This is an OpenRouter comparison for the model in [Jewkes’s brief](animation.md#lessons-from-other-animators). His fal bill covered a separate production. For a second test with a specified landing pose, both Wan 3.0 versions and Seedance 2.5 accept first and last frames.

## Still images on OpenRouter

| 1K output | Reference charge | Per image | 100 images |
| --- | --- | ---: | ---: |
| [FLUX 3.1 Image, fast](https://openrouter.ai/black-forest-labs/flux-3-1-image) | Included | $0.0075 | $0.75 |
| [FLUX 3.1 Image, high](https://openrouter.ai/api/v1/images/models/black-forest-labs/flux-3-1-image/endpoints) | Included | $0.015 | $1.50 |
| [Seedream 5.5](https://openrouter.ai/bytedance-seed/seedream-5-5) | No reference supplied | $0.020 | $2.00 |
| [Seedream 5.5 with one reference](https://openrouter.ai/api/v1/images/models/bytedance-seed/seedream-5-5/endpoints) | $0.008 per input | $0.028 | $2.80 |
| [Nano Banana 3](https://openrouter.ai/google/gemini-nano-banana-3) | Inputs billed separately | $0.0336 output | $3.36 output |

**Nano Banana 3** is a candidate for our next isolated prop or character still. Its [transparent PNG and layer tools](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/) could help with outlines against moving scenery. Test the edges over both snow and dark water before selecting a layer. We have not run a paid test. OpenRouter lists `google/gemini-nano-banana-3` at $1.50 per million input tokens, $7.50 per million text output tokens and $30 per million image output tokens. At that image rate, [Google’s output estimates](https://aistudio.google.com/docs/pricing#gemini-nano-banana-3) are $0.0336 at 1K, $0.0504 at 2K and $0.113 at 4K. Allow extra for the prompt, reference images, thinking and any text response.

## Planning a comparison

**Single calf.** Reuse the standing calf. Try one five-second take each on Wan 3.0, Prime and Seedance 2.5 for about **$1.95** with discounts or **$2.36** at list price. Compare with local Wan before buying more takes. Record the input, prompt, settings, actual charge and any fixes for each selected performance.

**Pip and the calf.** Twenty FLUX high images, twenty Seedream images with one reference each and five takes per character on each of the two Wan 3.0 models cost **$8.76** with discounts or **$12.86** at list price. [OpenRouter’s standard card fee](https://openrouter.ai/docs/faq) is 5.5% per credit purchase with a $0.80 minimum. A $10 top-up costs $10.80 before any taxes.
