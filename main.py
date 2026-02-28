from fastapi import FastAPI, Request, HTTPException
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from dotenv import load_dotenv
import os
import re

load_dotenv()

CHANNEL_ACCESS_TOKEN = os.getenv("CHANNEL_ACCESS_TOKEN")
CHANNEL_SECRET = os.getenv("CHANNEL_SECRET")

app = FastAPI()

line_bot_api = LineBotApi(CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(CHANNEL_SECRET)

room_state = {}

@app.get("/")
def home():
    return {"message": "LINE Bot Running"}

@app.post("/webhook")
async def webhook(req: Request):
    signature = req.headers.get("X-Line-Signature", "")
    body = await req.body()
    body = body.decode("utf-8")

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    return "OK"

def get_room_key(event):
    if event.source.type == "user":
        return event.source.user_id
    elif event.source.type == "group":
        return event.source.group_id
    elif event.source.type == "room":
        return event.source.room_id

def typo_normalization(text: str):
    text = text.lower().strip()

    replacements = {
        "เวบ": "เว็บ",
        "เว็ป": "เว็บ",
        "เว้บ": "เว็บ",
        "เวป": "เว็บ",
        "ทัม": "ทำ",
        "คับ": "ครับ",
        "คร้าบ": "ครับ",
        "ครัช": "ครับ",
        "จ้า": "ค่ะ",
        "จร้า": "ค่ะ",
        "มั้ย": "ไหม",
        "เท่าไร": "เท่าไหร่",
    }

    for wrong, correct in replacements.items():
        text = text.replace(wrong, correct)

    return text

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):

    room_key = get_room_key(event)
    user_message = typo_normalization(event.message.text)

    print("ROOM:", room_key)

    if room_key in room_state and room_state[room_key] == "done":
        return

    if re.search(r"(สวัสดี|hello|hi|หวัดดี|ดีครับ|ดีค่ะ|ดีคะ|ดีงับ|สวัสดีค่ะ|สวัสดีคะ|สวัสดีคับ|หวัดดีคับ|หวัดดีค่ะ|หวัดดีคะ|หวัดดีงับ)", user_message):

        room_state[room_key] = "collecting"

        reply_message = (
            "สวัสดีค่ะ 😊\n\n"
            "รับพัฒนาเว็บไซต์ / เว็บขายของ / เว็บร้านอหาร / ระบบต่าง ๆ\n\n"
            "รบกวนแจ้งข้อมูลเบื้องต้นหน่อยนะคะ:\n"
            "1️⃣ ต้องการทำเว็บประเภทไหน\n"
            "2️⃣ งบประมาณโดยประมาณ\n"
            "3️⃣ ต้องการเสร็จเมื่อไหร่\n\n"
            "พิมพ์รายละเอียดได้เลยค่ะ 👇"
        )

        line_bot_api.reply_message(
            event.reply_token, TextSendMessage(text=reply_message)
        )
        return

    if re.search(
        r"(ทำเว็บ|สร้างเว็บ|เว็บขายของ|ราคา|งบ|กี่วัน|ระยะเวลา|แก้เว็บ|ระบบ|ดึงข้อมูล|เชื่อมฐานข้อมูล|สอบถามเรื่อง|เว็บ)",
        user_message,
    ):

        room_state[room_key] = "done"

        reply_message = (
            "ขอบคุณสำหรับรายละเอียดค่ะ 🙏\n\n"
            "ดิฉันได้รับข้อมูลเรียบร้อยแล้ว\n"
            "Developer จะติดต่อกลับโดยเร็วที่สุดค่ะ"
        )

        line_bot_api.reply_message(
            event.reply_token, TextSendMessage(text=reply_message)
        )
        return

    if room_key in room_state and room_state[room_key] == "collecting":

        room_state[room_key] = "done"

        reply_message = (
            "รับข้อมูลเรียบร้อยค่ะ 🙏\n\n" "ดิฉันได้รับรายละเอียดแล้ว\n" "Developer จะติดต่อกลับโดยเร็วที่สุดค่ะ"
        )

        line_bot_api.reply_message(
            event.reply_token, TextSendMessage(text=reply_message)
        )
        return
