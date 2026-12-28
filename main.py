import os, requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]

video = "https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4"

r = requests.post(
    f"https://api.telegram.org/bot{TOKEN}/sendVideo",
    data={"chat_id": CHAT, "video": video, "caption": "تيست فيديو"},
    timeout=60,
)
print(r.status_code)
print(r.text)
