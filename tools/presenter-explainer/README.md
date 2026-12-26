# Presenter explainer builder

Builds a Telugu explainer with a presenter character (16:9 long video + 9:16 Short), a thumbnail and SEO text.

1. Generate narration WAVs with the voice you want into `videos/audio/` (names: `s1`, `s3`..`s9`, `short`; see `script.json`).
2. `python build.py` (needs pillow, numpy, imageio-ffmpeg) writes `videos/out/`.

The narration in this repo was generated with a stock Telugu voice, not a clone of anyone's voice.
Content is based on leaks and rumours from a public video; launch dates marked "confirmed" follow that video.

Full-length version (10 chapters, about 7 min):

    SCRIPT=script_full.json AUDIO_DIR=audio_full PREFIX=_full python build.py
