# 3D explainer demo

Chinna 3D explainer demo. Phone box 3D lo thirigi, screen lo launch card, approved presenter portrait corner lo.

- `build_demo.py`: software 3D renderer (numpy + Pillow), painter's algorithm, ffmpeg encode.
- Run: `python build_demo.py --audio narration.wav --portrait ../character/master/front_portrait.png --out demo_3d.mp4`

Limitations:
- Simple box phone, not a realistic model.
- Screen text English only (Telugu font installed ledu).
- Screen specs (battery, camera, price) are placeholders. Final video ki verify cheyyali.
