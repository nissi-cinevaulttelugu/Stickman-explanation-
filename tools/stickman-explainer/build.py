"""Build the stickman explainer (long 16:9 + Short 9:16), thumbnail and SEO text.

Inputs : videos/script.json, videos/audio/*.wav (from generate_speech)
Outputs: videos/out/long.mp4, videos/out/short.mp4, videos/out/thumbnail.jpg,
         videos/out/long_seo.txt, videos/out/short_seo.txt
Needs  : pillow, numpy, imageio-ffmpeg (ffmpeg binary is taken from imageio_ffmpeg)
"""
import json, os, subprocess, wave
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
TMP = os.path.join(ROOT, "tmp")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
PRESENTER = os.path.join(ROOT, "assets", "presenter_fullbody.png")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG = (246, 246, 241)
INK = (30, 30, 30)
ACCENT = (0, 122, 204)
PAD = 0.5  # seconds of silence after each scene

SCRIPT = os.environ.get("SCRIPT", "script.json")
AUDIO_DIR = os.environ.get("AUDIO_DIR", "audio")
PREFIX = os.environ.get("PREFIX", "")
script = json.load(open(os.path.join(ROOT, SCRIPT), encoding="utf-8"))


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def wav_len(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def stickman(d, x, y, s=1.0, pointing=False, color=None):
    """Draw a simple stick figure with its feet at (x, y)."""
    INK_ = color or INK
    head_r = int(38 * s)
    hy = y - int(230 * s)
    d.ellipse([x - head_r, hy - head_r, x + head_r, hy + head_r], outline=INK_, width=int(7 * s))
    d.line([x, hy + head_r, x, y - int(110 * s)], fill=INK_, width=int(8 * s))  # body
    d.line([x, y - int(110 * s), x - int(60 * s), y], fill=INK_, width=int(8 * s))  # left leg
    d.line([x, y - int(110 * s), x + int(60 * s), y], fill=INK_, width=int(8 * s))  # right leg
    sh = y - int(180 * s)
    d.line([x, sh, x - int(70 * s), sh + int(60 * s)], fill=INK_, width=int(8 * s))  # left arm
    if pointing:
        d.line([x, sh, x + int(120 * s), sh - int(60 * s)], fill=INK_, width=int(8 * s))
    else:
        d.line([x, sh, x + int(70 * s), sh + int(60 * s)], fill=INK_, width=int(8 * s))
    # smile
    d.arc([x - int(18 * s), hy - int(5 * s), x + int(18 * s), hy + int(22 * s)], 20, 160, fill=INK_, width=int(4 * s))


def presenter(img, cx, base_y, height):
    """Paste the presenter character (transparent PNG cut from the character sheet).

    cx: horizontal centre, base_y: feet line, height: figure height in pixels.
    """
    pic = Image.open(PRESENTER).convert("RGBA")
    width = int(pic.width * height / pic.height)
    pic = pic.resize((width, int(height)), Image.LANCZOS)
    img.paste(pic, (int(cx - width / 2), int(base_y - height)), pic)


def phone(d, x, y, w, h, brand, sub):
    d.rounded_rectangle([x, y, x + w, y + h], radius=int(w * 0.12), fill=(40, 40, 46), outline=INK, width=6)
    d.rounded_rectangle([x + w * 0.08, y + h * 0.1, x + w * 0.92, y + h * 0.86], radius=12, fill=(255, 255, 255))
    f1 = font(int(w * 0.13), bold=True)
    f2 = font(int(w * 0.09))
    d.text((x + w / 2, y + h * 0.40), brand, font=f1, fill=INK, anchor="mm")
    d.text((x + w / 2, y + h * 0.58), sub, font=f2, fill=ACCENT, anchor="mm")


def scene_image(scene, idx, total, w, h):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    s = w / 1280.0
    # title + chapter
    d.text((w / 2, 60 * s), scene["title"], font=font(int(46 * s), True), fill=INK, anchor="mm")
    d.text((w / 2, 115 * s), scene["chapter"], font=font(int(28 * s)), fill=ACCENT, anchor="mm")
    # stickman presenter
    presenter(img, w * 0.28, h * 0.86, h * 0.66)
    # phone with the scene's brand
    brand, sub = scene.get("brand", ""), scene.get("sub", "")
    if brand:
        phone(d, int(w * 0.52), int(h * 0.30), int(w * 0.26), int(h * 0.52), brand, sub)
    # label ribbon
    lab = scene.get("label", "")
    d.rounded_rectangle([w * 0.05, h * 0.88, w * 0.05 + len(lab) * 15 * s + 40 * s, h * 0.88 + 56 * s],
                        radius=12, fill=ACCENT)
    d.text((w * 0.05 + 20 * s, h * 0.88 + 28 * s), lab, font=font(int(26 * s), True), fill=(255, 255, 255), anchor="lm")
    d.text((w * 0.95, h * 0.97), f"{idx + 1}/{total}", font=font(int(22 * s)), fill=INK, anchor="rs")
    return img


BRANDS = {
    "s1": ("JAN 2027", "phone launches"),
    "s3": ("iQOO 16", "+ 16s  |  Jan 7"),
    "s4": ("Xiaomi 18 Pro", "Jan 7"),
    "s5": ("OPPO Reno 17", "Jan 7"),
    "s6": ("Realme 17 Ultra", "mid January"),
    "s7": ("Redmi Note 17", "Jan 5"),
    "s8": ("Nothing 4c", "Samsung S27: Feb"),
    "s9": ("Prices", "watch the leaks"),
}

# ---------- long video ----------
clips, chapters, t = [], [], 0.0
for i, sc in enumerate(script["scenes"]):
    sc.setdefault("brand", BRANDS.get(sc["id"], ("", ""))[0])
    sc.setdefault("sub", BRANDS.get(sc["id"], ("", ""))[1])
    wav = os.path.join(ROOT, AUDIO_DIR, sc["id"] + ".wav")
    dur = wav_len(wav) + PAD
    png = os.path.join(TMP, f"long_{sc['id']}.png")
    scene_image(sc, i, len(script["scenes"]), 1280, 720).save(png)
    clip = os.path.join(TMP, f"long_{sc['id']}.mp4")
    subprocess.run([FF, "-y", "-loglevel", "error", "-loop", "1", "-i", png, "-i", wav,
                    "-af", f"apad=pad_dur={PAD}", "-t", f"{dur:.2f}",
                    "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "25",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", clip], check=True)
    clips.append(clip)
    chapters.append((t, sc["chapter"]))
    t += dur

lst = os.path.join(TMP, "long_list.txt")
open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
long_mp4 = os.path.join(OUT, f"long{PREFIX}.mp4")
subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                "-c", "copy", long_mp4], check=True)


def ts(sec):
    m, s = divmod(int(sec), 60)
    return f"{m}:{s:02d}"


chapter_lines = "\n".join(f"{ts(sec)} {name}" for sec, name in chapters)
TITLE_LONG = os.environ.get("TITLE_LONG") or "January 2027 Upcoming Phones: iQOO 16, Xiaomi 18 Pro, Reno 17, Realme 17 Ultra & More (Telugu)"
DESC_LONG = f"""{TITLE_LONG}

జనవరి 2027 లో రాబోయే స్మార్ట్‌ఫోన్లు ఏమిటి? ఈ వీడియోలో లాంచ్ తేదీలు, expected ఫీచర్లు, అంచనా ధరలు చూడండి.

Upcoming phones in January 2027 in Telugu: launch dates, expected features and expected prices in India.

Important: This video is based on leaks and rumours. Only the launches that the companies have confirmed are marked as confirmed. Prices and specs can change.

Chapters:
{chapter_lines}

Phones covered: iQOO 16, iQOO 16s, Xiaomi 18 Pro, OPPO Reno 17 series, Realme 17 Ultra, Redmi Note 17 series, Nothing 4c, Samsung S27

#Upcoming Mobiles #January2027 #UpcomingSmartphones #MobileLaunches #SmartphoneNews #TechNewsTelugu #Telugu
"""
open(os.path.join(OUT, f"long{PREFIX}_seo.txt"), "w", encoding="utf-8").write(DESC_LONG)

# ---------- thumbnail ----------
th = Image.new("RGB", (1280, 720), (20, 24, 40))
td = ImageDraw.Draw(th)
presenter(th, 230, 700, 600)  # draw first so the title text sits on top
td.text((640, 120), "JAN 2027", font=font(130, True), fill=(255, 205, 40), anchor="mm")
td.text((640, 225), "UPCOMING PHONES", font=font(70, True), fill=(255, 255, 255), anchor="mm")
td.rounded_rectangle([560, 330, 1200, 660], radius=34, fill=(255, 255, 255))
for i, name in enumerate(["iQOO 16", "Xiaomi 18 Pro", "Reno 17", "Redmi Note 17", "Realme 17 Ultra"]):
    td.text((880, 380 + i * 52), name, font=font(40, True), fill=INK, anchor="mm")
td.text((640, 690), "Telugu", font=font(40, True), fill=(120, 200, 255), anchor="mm")
th.save(os.path.join(OUT, "thumbnail.jpg"), quality=92)

# ---------- short (9:16) ----------
sh = script["short"]
sh_wav = os.path.join(ROOT, AUDIO_DIR, "short.wav")
sh_dur = wav_len(sh_wav) + PAD
short_png = os.path.join(TMP, "short.png")
img = Image.new("RGB", (1080, 1920), BG)
d = ImageDraw.Draw(img)
d.text((540, 140), "JAN 2027", font=font(110, True), fill=INK, anchor="mm")
d.text((540, 260), "Upcoming Phones", font=font(70, True), fill=ACCENT, anchor="mm")
presenter(img, 300, 1560, 1000)
phone(d, 560, 800, 400, 760, "iQOO 16", "Jan 7")
for i, line in enumerate(["Jan 5: Redmi Note 17", "Jan 7: Xiaomi 18 Pro", "Jan 7: Reno 17", "Mid Jan: Realme 17 Ultra"]):
    d.text((540, 1650 + i * 55), line, font=font(40, True), fill=INK, anchor="mm")
d.text((540, 1880), "Rumours & leaks", font=font(34), fill=INK, anchor="mm")
img.save(short_png)
short_mp4 = os.path.join(OUT, "short.mp4")
subprocess.run([FF, "-y", "-loglevel", "error", "-loop", "1", "-i", short_png, "-i", sh_wav,
                "-af", f"apad=pad_dur={PAD}", "-t", f"{sh_dur:.2f}",
                "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "25",
                "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", short_mp4], check=True)
TITLE_SHORT = "Jan 2027 Phones in 1 Minute! iQOO 16, Xiaomi 18 Pro, Reno 17 #Shorts"
DESC_SHORT = f"""{TITLE_SHORT}

జనవరి 2027 లో వచ్చే ఫోన్లు ఒక్క నిమిషంలో. Full video link: (add after upload)

Based on leaks and rumours. #Shorts #UpcomingMobiles #January2027 #TechNewsTelugu
"""
open(os.path.join(OUT, "short_seo.txt"), "w", encoding="utf-8").write(DESC_SHORT)

print("long duration:", round(t, 1), "s  short:", round(sh_dur, 1), "s")
print(chapter_lines)
