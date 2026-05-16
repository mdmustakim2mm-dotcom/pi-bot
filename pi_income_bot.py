import logging
import os
from aiohttp import web
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== আপনার তথ্য এখানে দিন =====
BOT_TOKEN    = "8473946876:AAHY0M2CTTynk56jzDtaeNp5Stdf-nAfxt0"       # BotFather থেকে নিন
WEBAPP_URL   = "https://pincomeof.blogspot.com/"  # আপনার Blogger URL
# ==================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user      = update.effective_user
    user_id   = str(user.id)
    user_name = user.first_name or "বন্ধু"

    # start_param ধরা — ?start=REFERRER_ID
    ref_id = context.args[0] if context.args else None

    # WebApp URL তৈরি — ref_id থাকলে start_param যোগ করা
    if ref_id and ref_id != user_id:
        webapp_url = f"{WEBAPP_URL}?tgWebAppStartParam={ref_id}"
    else:
        webapp_url = WEBAPP_URL

    # WebApp বাটন
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            text="🚀 PI INCOME খুলুন",
            web_app=WebAppInfo(url=webapp_url)
        )],
        [InlineKeyboardButton(
            text="👥 বন্ধুকে Invite করুন",
            url=f"https://t.me/share/url?url=https://t.me/{context.bot.username}?start={user_id}&text=🤑 PI INCOME-এ join করুন! আমার link দিয়ে join করলে পাবেন +50 PI bonus!"
        )]
    ])

    welcome_text = (
        f"👋 স্বাগতম, {user_name}!\n\n"
        f"💰 *PI INCOME* — প্রতিদিন উপার্জন করুন!\n\n"
        f"✅ Daily Check-in bonus\n"
        f"✅ Tasks সম্পন্ন করে PI earn করুন\n"
        f"✅ বন্ধু invite করে +200 PI পান\n"
        f"✅ Spin করে জিতুন!\n\n"
        f"⬇️ নিচের বাটনে চাপুন এবং শুরু করুন!"
    )

    if ref_id and ref_id != user_id:
        welcome_text += f"\n\n🎁 _আপনি একটি referral link দিয়ে এসেছেন! +50 PI Welcome Bonus পাবেন!_"

    await update.message.reply_text(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    await update.message.reply_text(
        f"📋 *PI INCOME Help*\n\n"
        f"🔗 আপনার Referral Link:\n"
        f"`https://t.me/{context.bot.username}?start={user_id}`\n\n"
        f"এই link বন্ধুদের দিন — তারা join করলে আপনি +200 PI পাবেন!",
        parse_mode="Markdown"
    )

# Render-এর জন্য ফ্রি পোর্ট সার্ভার সেটআপ
async def handle_root(request):
    return web.Response(text="Bot is running completely fine!")

async def start_server():
    app = web.Application()
    app.router.add_get('/', handle_root)
    runner = web.AppRunner(app)
    await runner.setup()
    # Render নিজে থেকেই একটি PORT এনভায়রনমেন্ট ভেরিয়েবল দেয়, না থাকলে ডিফল্ট ৮০৮০
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    logger.info(f"Web server started on port {port}")

async def main():
    # ব্যাকগ্রাউন্ড ওয়েব সার্ভার চালু করা যাতে রেন্ডার অ্যাপ বন্ধ না করে
    await start_server()
    
    # টেলিগ্রাম বট অ্যাপ্লিকেশন শুরু
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help",  help_command))
    
    logger.info("Bot চালু হচ্ছে...")
    
    # run_polling সরাসরি স্ক্রিপ্ট ব্লক করে, তাই এটিকে asyncio-র মাধ্যমে সঠিকভাবে চালানো হচ্ছে
    await app.initialize()
    await app.start()
    await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    
    # বটটিকে চিরকাল সচল রাখার লুপ
    while True:
        await asyncio.sleep(3600)

if __name__ == "__main__":
    asyncio.run(main())
