import os, requests, random, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

GEMINI = os.environ["GEMINI_API_KEY"]
PIXABAY = os.environ["PIXABAY_API_KEY"]
TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]

# 1) النص من Gemini
prompt = "اكتب تذكيرا دينيا قصيرا جدا بالعربية، سطرين فقط، بدون شرح، عن الصبر أو الذكر أو الصلاة. لا تذكر أنك ذكاء اصطناعي."
r = requests.post(
    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI}",
    json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=60)
text = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
print(text)

# 2) فيديو من Pixabay
q = random.choice(["nature", "ocean", "sky clouds", "forest", "sunset"])
r = requests.get("https://pixabay.com/api/videos/", params={
    "key": PIXABAY, "q": q, "per_page": 20, "safesearch": "true"}, timeout=60)
hits = [h for h in r.json()["hits"] if h["videos"].get("medium")]
hit = random.choice(hits)
url = hit["videos"]["medium"]["url"]
open("in.mp4", "wb").write(requests.get(url, timeout=120).content)

# 3) صورة النص الشفافة
img = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rectangle([0, 430, 720, 850], fill=(0, 0, 0, 140))
font_path = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
font = ImageFont.truetype(font_path, 52)
lines = []
for part in text.split("\n"):
    lines += textwrap.wrap(part, 22)
y = 640 - len(lines) * 40
for line in lines:
    shaped = get_display(arabic_reshaper.reshape(line))
    w = d.textlength(shaped, font=font)
    d.text(((720 - w) / 2, y), shaped, font=font, fill=(255, 255, 255, 255))
    y += 80
img.save("text.png")

# 4) تركيب الفيديو 15 ثانية عمودي
subprocess.run(["ffmpeg", "-y", "-i", "in.mp4", "-i", "text.png",
    "-filter_complex", "[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,trim=0:15,setpts=PTS-STARTPTS[bg];[bg][1:v]overlay=0:0",
    "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "out.mp4"], check=True)

# 5) الإرسال لتيليغرام
with open("out.mp4", "rb") as f:
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendVideo",
        data={"chat_id": CHAT, "caption": text},
        files={"video": f}, timeout=180)
print("done")
