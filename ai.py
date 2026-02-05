import telebot
import requests

# ===== CONFIG =====
BOT_TOKEN = "8432306055:AAGpVw4u_gxs0Wstbqu4oFIT8NuZoBSWQCw"
GEMINI_API_KEY = "AIzaSyC51H5ZIYqhLrBT4cfAQec82P7OAUT5jHA"

bot = telebot.TeleBot(BOT_TOKEN)

# simple memory (per user last 5 messages)
user_memory = {}

def ask_gemini(user_id, user_text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={GEMINI_API_KEY}"

    history = user_memory.get(user_id, [])
    history.append({"role": "user", "text": user_text})
    history = history[-5:]  # keep last 5

    prompt = "You are a helpful, friendly AI assistant. Reply naturally in Bangla or English depending on the user.\n"
    for h in history:
        prompt += f"{h['role']}: {h['text']}\n"

    data = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    response = requests.post(url, json=data)
    result = response.json()

    reply = result["candidates"][0]["content"]["parts"][0]["text"]

    history.append({"role": "assistant", "text": reply})
    user_memory[user_id] = history

    return reply


# ===== COMMANDS =====

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "👋 হ্যালো! আমি TOUSHIF AI 🤖\n\n"
        "আমি Bangla ও English দুটোই বুঝি।\n"
        "যেকোনো প্রশ্ন করো।\n\n"
        "ℹ️ সাহায্যের জন্য /help লিখো"
    )

@bot.message_handler(commands=["help"])
def help_cmd(message):
    bot.reply_to(
        message,
        "🛠 আমি যা পারি:\n"
        "- সাধারণ প্রশ্নের উত্তর\n"
        "- Math solve\n"
        "- Bangla / English chat\n"
        "- পড়াশোনায় সাহায্য\n\n"
        "শুধু মেসেজ পাঠাও 🙂"
    )

# ===== MAIN CHAT =====

@bot.message_handler(func=lambda m: True)
def chat(message):
    try:
        user_id = message.from_user.id
        user_text = message.text.strip()

        if not user_text:
            bot.reply_to(message, "কিছু লিখে পাঠাও 🙂")
            return

        reply = ask_gemini(user_id, user_text)
        bot.reply_to(message, reply)

    except Exception:
        bot.reply_to(message, "⚠️ এখন একটু সমস্যা হচ্ছে, পরে চেষ্টা করো।")


print("Bot is running...")
bot.polling()