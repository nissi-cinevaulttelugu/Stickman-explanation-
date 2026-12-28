"""3D explainer demo: a phone rotates in 3D (software renderer, painter's algorithm),
its screen shows the scene's launch card, and the approved presenter portrait sits in the corner.

Inputs : --audio narration.wav, --portrait character/master/front_portrait.png
Output : --out demo_3d.mp4
Needs  : pillow, numpy, imageio-ffmpeg
"""
import argparse, math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1280, 720, 25
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

SCENES = [  # (screen title, screen sub, caption)
    ("iQOO 16", "Jan 7 · flagship", "iQOO 16  ·  Jan 7"),
    ("Xiaomi 18 Pro", "back privacy display", "Xiaomi 18 Pro  ·  Jan 7"),
]

def font(sz, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT, sz)

def wav_len(p):
    with wave.open(p, "rb") as w:
        return w.getnframes() / float(w.getframerate())

def screen_texture(title, sub):
    tw, th = 600, 1200
    im = Image.new("RGB", (tw, th), (250, 250, 252))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, tw, 180], fill=(18, 22, 40))
    d.text((tw / 2, 90), "JAN 2027", font=font(56), fill=(255, 205, 40), anchor="mm")
    d.text((tw / 2, 480), title, font=font(70), fill=(20, 20, 30), anchor="mm")
    d.text((tw / 2, 580), sub, font=font(38, False), fill=(0, 122, 204), anchor="mm")
    for i, (lab, val) in enumerate([("Battery", "7000+ mAh"), ("Camera", "50 MP"), ("Price", "rumour")]):
        y = 720 + i * 130
        d.rounded_rectangle([60, y, tw - 60, y + 100], radius=24, fill=(232, 238, 248))
        d.text((90, y + 50), lab, font=font(36, False), fill=(60, 60, 80), anchor="lm")
        d.text((tw - 90, y + 50), val, font=font(36), fill=(20, 20, 30), anchor="rm")
    return im

def box_faces(w, h, dpt):
    """Phone as a box. Returns (corners3d, face_list) with face=(indices, normal, is_screen)."""
    x, y, z = w / 2, h / 2, dpt / 2
    v = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z],
                  [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]], float)
    faces = [
        ([4, 5, 6, 7], (0, 0, 1), True),   # front = screen
        ([1, 0, 3, 2], (0, 0, -1), False),  # back
        ([0, 4, 7, 3], (-1, 0, 0), False),
        ([5, 1, 2, 6], (1, 0, 0), False),
        ([3, 7, 6, 2], (0, 1, 0), False),
        ([0, 1, 5, 4], (0, -1, 0), False),
    ]
    return v, faces

def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

def project(p, f=1150, cz=4.8):
    z = p[2] + cz
    return (W / 2 + f * p[0] / z, H / 2 - f * p[1] / z)

def render_frame(t, dur, tex, portrait, caption, title_card):
    bg = Image.new("RGB", (W, H))
    arr = np.zeros((H, W, 3), np.uint8)
    yy = np.linspace(0, 1, H)[:, None]
    arr[:] = (np.array([14, 18, 34]) * (1 - yy) + np.array([30, 36, 66]) * yy)[:, None, :].reshape(H, 1, 3).repeat(W, 1).astype(np.uint8)
    bg = Image.fromarray(arr)
    d = ImageDraw.Draw(bg)

    # ground shadow
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).ellipse([W / 2 - 260, H * 0.80, W / 2 + 260, H * 0.90], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    bg.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh)

    # phone pose: spins, then tilts gently
    yaw = -0.7 + 1.4 * (t / dur) + 0.25 * math.sin(t * 1.3)
    pitch = 0.18 * math.sin(t * 0.9)
    R = rot_x(pitch) @ rot_y(yaw)
    verts, faces = box_faces(1.0, 1.9, 0.14)
    P = (R @ verts.T).T
    sc = [project(p) for p in P]
    light = np.array([-0.4, 0.6, 0.7]); light /= np.linalg.norm(light)

    draw_list = []
    for idx, normal, is_screen in faces:
        n = R @ np.array(normal, float)
        if n[2] <= 0:  # back-face cull (camera looks down -z)
            continue
        depth = np.mean([P[i][2] for i in idx])
        draw_list.append((depth, idx, n, is_screen))
    draw_list.sort(key=lambda x: x[0])  # far first

    for depth, idx, n, is_screen in draw_list:
        pts = [sc[i] for i in idx]
        if is_screen:
            # map the screen texture onto the projected quad (bilinear QUAD transform)
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
            ow, oh = max(1, x1 - x0), max(1, y1 - y0)
            # quad order in output: corners of bounding box, mapped to texture corners
            # order chosen to match projected corners 4,5,6,7 (front face)
            c = {idx[k]: (pts[k][0] - x0, pts[k][1] - y0) for k in range(4)}
            tl, tr, br, bl = c[4], c[5], c[6], c[7]
            tex_r = tex.resize((ow, oh))
            # build a mask of the projected polygon
            mask = Image.new("L", (ow, oh), 0)
            ImageDraw.Draw(mask).polygon([tl, tr, br, bl], fill=255)
            # PIL QUAD: data = source quad (in texture coords) for each output corner (ul, ll, lr, ur)
            tw, th = tex.size
            quad = (0, 0, 0, th, tw, th, tw, 0)
            warped = tex.transform((ow, oh), Image.QUAD, data=(0, 0, 0, th, tw, th, tw, 0),
                                   resample=Image.BILINEAR)
            # shade the screen slightly with the light
            shade = float(np.clip(0.75 + 0.35 * n @ light, 0.5, 1.0))
            warped = Image.eval(warped, lambda v: int(v * shade))
            bg.paste(warped, (x0, y0), mask)
        else:
            base = np.array([46, 50, 72], float)
            shade = float(np.clip(0.45 + 0.6 * max(0.0, n @ light), 0.3, 1.0))
            col = tuple(int(c * shade) for c in base + np.array([18, 18, 30]))
            d.polygon(pts, fill=col, outline=(90, 96, 128))

    # title card text
    d.text((W / 2, 56), title_card, font=font(44), fill=(255, 255, 255), anchor="mm")
    # caption bar
    d.rounded_rectangle([60, H - 120, W * 0.62, H - 50], radius=18, fill=(0, 122, 204))
    d.text((90, H - 85), caption, font=font(38), fill=(255, 255, 255), anchor="lm")

    # presenter portrait (approved character) in a circle, bottom-right
    pr = portrait.resize((230, 230))
    mask = Image.new("L", (230, 230), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 229, 229], fill=255)
    ring = Image.new("RGB", (246, 246), (0, 122, 204))
    rmask = Image.new("L", (246, 246), 0)
    ImageDraw.Draw(rmask).ellipse([0, 0, 245, 245], fill=255)
    bg.paste(ring, (W - 300, H - 290), rmask)
    bg.paste(pr, (W - 292, H - 282), mask)
    return bg

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--portrait", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    dur = wav_len(a.audio) + 0.6
    portrait = Image.open(a.portrait).convert("RGB")
    # crop to the face/upper body (square) for the circular badge
    pw, ph = portrait.size
    s = min(pw, ph) * 0.9
    portrait = portrait.crop((int(pw / 2 - s / 2), int(ph * 0.08), int(pw / 2 + s / 2), int(ph * 0.08 + s)))

    tmp = os.path.join(os.path.dirname(os.path.abspath(a.out)), "_frames")
    os.makedirs(tmp, exist_ok=True)
    n = int(dur * FPS)
    seg = dur / len(SCENES)
    for i in range(n):
        t = i / FPS
        k = min(int(t / seg), len(SCENES) - 1)
        title, sub, caption = SCENES[k]
        tex = screen_texture(title, sub)
        frame = render_frame(t, dur, tex, portrait, caption, "3D Explainer · Upcoming Phones")
        frame.save(os.path.join(tmp, f"f{i:05d}.png"))

    subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                    os.path.join(tmp, "f%05d.png"), "-i", a.audio,
                    "-af", "apad", "-t", f"{dur:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", a.out], check=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print("wrote", a.out, round(dur, 2), "s")

if __name__ == "__main__":
    main()
