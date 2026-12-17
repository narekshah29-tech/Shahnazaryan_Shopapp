
import os
import requests
from flask import Flask, request
from threading import Thread

app = Flask(__name__)

TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_URL = os.environ["WEBHOOK_URL"]
SECRET = os.environ["WEBHOOK_SECRET"]

API = f"https://api.telegram.org/bot{TOKEN}/"
SHOP = "https://shahnazaryan-shop-production.up.railway.app/"

def send(chat_id, text, keyboard=None):
    data = {"chat_id": chat_id, "text": text}
    if keyboard:
        data["reply_markup"] = keyboard
    requests.post(API + "sendMessage", json=data, timeout=20)

def menu():
    return {
        "keyboard": [
            [{"text": "🎮 Խաղեր"}, {"text": "💎 Պրեմիում / Աստղեր"}],
            [{"text": "👤 Իմ Պրոֆիլը"}, {"text": "📦 Իմ պատվերները"}],
            [{"text": "📞 Օգնություն"}],
            [{"text": "🛍 Բացել Mini App-ը",
              "web_app": {"url": SHOP}}]
        ],
        "resize_keyboard": True
    }

def contact_button():
    return {
        "keyboard": [[{
            "text": "📱 Հաստատել հեռախոսահամարը",
            "request_contact": True
        }]],
        "resize_keyboard": True,
        "one_time_keyboard": True
    }

def shop_button():
    return {
        "inline_keyboard": [[{
            "text": "🛍 OPEN SHOP",
            "web_app": {"url": SHOP}
        }]]
    }

def handle(update):
    msg = update.get("message")
    if not msg:
        return

    chat_id = msg["chat"]["id"]
    user_id = msg["from"]["id"]
    text = msg.get("text", "")

    if text == "/start":
        send(
            chat_id,
            "👋 Բարի գալուստ Shahnazaryan Shop!\n\n"
            "Շարունակելու համար հաստատիր հեռախոսահամարդ։",
            contact_button()
        )
        return

    if "contact" in msg:
        contact = msg["contact"]
        if contact.get("user_id") != user_id:
            send(chat_id, "❌ Խնդրում եմ ուղարկել քո սեփական համարը։")
            return

        send(
            chat_id,
            "✅ Հեռախոսահամարը հաստատված է։\n"
            "Բարի գալուստ Shahnazaryan Shop!",
            menu()
        )
        send(chat_id, "🛍 Բացիր մեր խանութը։", shop_button())
        return

    if text == "🎮 Խաղեր":
        send(chat_id, "🎮 Խաղերի ցանկը՝\nԲացիր խանութը և ընտրիր խաղդ։",
             shop_button())

    elif text == "💎 Պրեմիում / Աստղեր":
        send(chat_id, "💎 Պրեմիում և այլ ծառայություններ՝",
             shop_button())

    elif text == "👤 Իմ Պրոֆիլը":
        send(
            chat_id,
            f"👤 Քո պրոֆիլը\n\n"
            f"🆔 ID: {user_id}\n"
            f"💰 Բալանս: 0 AMD\n"
            f"🛒 Գնումներ: Խանութում"
        )

    elif text == "📦 Իմ պատվերները":
        send(chat_id, "📦 Պատվերները կարող ես կատարել մեր խանութում։",
             shop_button())

    elif text == "📞 Օգնություն":
        send(chat_id, "📞 Օգնության համար կարող ես կապ հաստատել խանութի հետ։")

    elif text == "🛍 Բացել Mini App-ը":
        send(chat_id, "🛍 Բացիր մեր խանութը։", shop_button())

@app.route("/")
def home():
    return "Shahnazaryan Bot is running!"

@app.route("/webhook/" + SECRET, methods=["POST"])
def webhook():
    update = request.get_json(silent=True)
    if update:
        Thread(target=handle, args=(update,)).start()
    return "OK"

if __name__ == "__main__":
    requests.post(
        API + "setWebhook",
        json={
            "url": WEBHOOK_URL + "/webhook/" + SECRET,
            "secret_token": SECRET
        },
        timeout=20
    )
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
      
