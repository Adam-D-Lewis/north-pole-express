"""Temporary timing voice. Run only when replacing the rehearsal actor.
Uses kokoro-onnx 0.6.1 with the 1.0 model and voices from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
https://huggingface.co/hexgrad/Kokoro-82M
"""

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

k = Kokoro("audio/kokoro.onnx", "audio/voices.bin")
voice = (
    k.get_voice_style("am_michael") * 0.49
    + k.get_voice_style("am_fenrir") * 0.31
    + k.get_voice_style("am_santa") * 0.2
)
for j, (script, speed) in enumerate(
    [
        ("All aboard!", 0.806),
        ("All aboard for the North Pole!", 0.902),
        ("Good evening, everyone.", 0.955),
        ("Welcome aboard the North Pole Express.", 0.948),
        ("Tickets, please.", 0.888),
        ("Thank you.", 0.952),
        ("Oh, you got my favorite window.", 0.964),
    ]
):
    x, r = k.create(script, voice=voice, speed=speed, lang="en-us")
    idx = np.flatnonzero(abs(x) > 0.006)
    x = x[max(0, idx[0] - 920) : idx[-1] + 1190]
    print(j, script, len(x) / r, r, flush=True)
    sf.write("audio/line%d.wav" % j, x, r, subtype="PCM_24")
