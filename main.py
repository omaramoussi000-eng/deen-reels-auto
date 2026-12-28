import os, random, glob, subprocess, requests
from PIL import Image, ImageDraw, ImageFont

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
PIXABAY = os.environ["PIXABAY_API_KEY"]

verses = [
    ("قُلْ هُوَ اللَّهُ أَحَدٌ", 'Say, "He is Allah, [who is] One"'),
    ("إِنَّ اللَّهَ مَعَ الصَّابِرِينَ", "Indeed, Allah is with the patient"),
    ("أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ", "By the remembrance of Allah hearts are assured"),
]
arabic, english = random.choice(verses)

r = requests.get("https://pixabay.com/api/videos/", params={
    "key": PIXABAY, "q": "ocean", "per_page": 50,
}, timeout=30)
print(r.status_code)
print(r.text[:500])
hits = [h for h in r.json()["hits"] if h["videos"]["large"]["height"] >= h["videos"]["large"]["width"]]
print("vertical:", len(hits))
hit = random.choice(hits)
url = hit["videos"]["large"]["url"]
open("bg.mp4", "wb").write(requests.get(url, timeout=120).content)

W, H = 1080, 1920
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
fonts = glob.glob("/usr/share/fonts/**/Noto*Arabic*.ttf", recursive=True)
font_ar = ImageFont.truetype(fonts[0], 80)
font_en = ImageFont.truetype(fonts[0], 44)

def center(text, font, y):
    box = d.textbbox((0, 0), text, font=font)
    x = (W - (box[2] - box[0])) // 2
    d.text((x + 3, y + 3), text, font=font, fill=(0, 0, 0, 200))
    d.text((x, y), text, font=font, fill=(255, 255, 255, 255))

center(arabic, font_ar, H // 2 - 110)
center(english, font_en, H // 2 + 30)
img.save("text.png")

subprocess.run([
    "ffmpeg", "-y", "-stream_loop", "-1", "-i", "bg.mp4",
    "-i", "text.png", "-t", "15",
    "-filter_complex",
    "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
    "crop=1080:1920,eq=brightness=-0.15[bg];[bg][1:v]overlay=0:0",
    "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", "reel.mp4",
], check=True)

with open("reel.mp4", "rb") as f:
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendVideo",
        data={"chat_id": CHAT, "caption": arabic + "\n" + english},
        files={"video": f}, timeout=120,
    )
print(r.status_code)
print(r.text)
