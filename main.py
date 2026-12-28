import os, random, glob, subprocess, requests
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]

texts = [
    "اذكر الله\nيطمئن قلبك",
    "واصبر\nإن الله مع الصابرين",
    "الصلاة\nنور القلب",
    "استغفر الله\nيفتح لك الأبواب",
]
text = random.choice(texts)

W, H = 1080, 1920
img = Image.new("RGB", (W, H), (10, 40, 35))
d = ImageDraw.Draw(img)
for y in range(H):
    c = int(10 + 50 * y / H)
    d.line([(0, y), (W, y)], fill=(5, c, c - 5))

fonts = glob.glob("/usr/share/fonts/**/Noto*Arabic*.ttf", recursive=True)
print(fonts)
font = ImageFont.truetype(fonts[0], 110)

lines = [get_display(arabic_reshaper.reshape(l)) for l in text.split("\n")]
y = H // 2 - 160
for line in lines:
    box = d.textbbox((0, 0), line, font=font)
    x = (W - (box[2] - box[0])) // 2
    d.text((x, y), line, font=font, fill=(255, 255, 255))
    y += 180

img.save("bg.jpg")
subprocess.run([
    "ffmpeg", "-y", "-loop", "1", "-i", "bg.jpg",
    "-t", "10", "-r", "30", "-c:v", "libx264",
    "-pix_fmt", "yuv420p", "reel.mp4",
], check=True)

with open("reel.mp4", "rb") as f:
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendVideo",
        data={"chat_id": CHAT, "caption": text},
        files={"video": f},
        timeout=120,
    )
print(r.status_code)
print(r.text)
