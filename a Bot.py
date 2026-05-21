import logging
import requests
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# -------------------------------------------------------------
# ⚠️ ضع مفاتيحك الصحيحة هنا
TELEGRAM_TOKEN = "8889004688:AAFk6i_-ibDDiWGf9Z_h5gI1rC173_77re8"
GEMINI_API_KEY = "AIzaSyBdLkNMhgT_jn2zO5QtiQdyzmXfqhVS22s"
# -------------------------------------------------------------

COLLEGE_INFO = "أنت المساعد الذكي الرسمي لقسم الذكاء الاصطناعي في كلية تكنولوجيا المعلومات بجامعة الفلوجة. أجب باختصار وبلهجة عراقية ودودة."

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🤖 مرحباً بك في البوت الذكي الرسمي لقسم الذكاء الاصطناعي - جامعة الفلوجة!\n\n"
        "أنا المساعد الرقمي للدفعة الأولى. تكدر تسألني عن المواد، الأقسام، أو المستقبل المهني وسأجيبك فوراً! 🚀"
    )

def ask_gemini_direct(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "systemInstruction": {"parts": [{"text": COLLEGE_INFO}]}
    }
    try:
        response = requests.post(url, json=payload, headers=headers)
        res_json = response.json()
        if response.status_code == 200:
            return res_json['candidates'][0]['content']['parts'][0]['text']
        else:
            error_msg = res_json.get('error', {}).get('message', 'Unknown Error')
            return f"عذراً عيني، السيرفر رجع خطأ: {error_msg} (كود: {response.status_code})"
    except Exception as e:
        return f"واجهت مشكلة بالاتصال: {str(e)[:50]}"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    reply = ask_gemini_direct(user_message)
    await update.message.reply_text(reply)

# سيرفر وهمي لمنع منصة Render من إغلاق البوت
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()

def main():
    # تشغيل السيرفر الوهمي في خلفية النظام
    threading.Thread(target=run_health_server, daemon=True).start()

    application = Application.builder().token(TELEGRAM_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 البوت جاهز ومنطلق سحابياً...")
    application.run_polling()

if __name__ == '__main__':
    main()