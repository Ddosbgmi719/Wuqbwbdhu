import asyncio
import random
import time
import uuid
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

MAIN_ADMIN = 5300034004
ADMIN2_USERS = set()

MAX_DURATION = 300
COOLDOWN = 120
UPDATE_MODE = False

KEYS = {}
USERS = {}
LAST_USED = {}

SAVAGE_REPLIES = [
    "💀⚡ BGMI KI GAAND HI MAR LOGE KYA AB?\n⚡ 300 SECOND ENOUGH ⚡",
    "🔥 OYE HERO! SERVER TODNA HAI KYA?\n⚡ 300 SEC MAX ⚡",
    "😈 SYSTEM KO NASA BANAYEGA KYA?\n⚡ LIMIT = 300 SEC ⚡",
]

def is_admin(uid):
    return uid == MAIN_ADMIN or uid in ADMIN2_USERS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id

    if is_admin(uid):
        await update.message.reply_text("👑 Welcome Admin! Full Access Granted")
    else:
        await update.message.reply_text("❌ Unauthorised Login\nContact admin")


async def update_on(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global UPDATE_MODE
    if update.effective_user.id != MAIN_ADMIN:
        return await update.message.reply_text("❌ Only Main Admin")
    UPDATE_MODE = True
    await update.message.reply_text("🚧 UPDATE MODE ENABLED")


async def update_off(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global UPDATE_MODE
    if update.effective_user.id != MAIN_ADMIN:
        return await update.message.reply_text("❌ Only Main Admin")
    UPDATE_MODE = False
    await update.message.reply_text("✅ UPDATE MODE DISABLED")


async def admin2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != MAIN_ADMIN:
        return await update.message.reply_text("❌ Only Main Admin")
    try:
        action = context.args[0]
        uid = int(context.args[1])
    except:
        return await update.message.reply_text("/admin2 add/remove <id>")

    if action == "add":
        ADMIN2_USERS.add(uid)
        await update.message.reply_text(f"✅ Admin2 Added {uid}")
    elif action == "remove":
        ADMIN2_USERS.discard(uid)
        await update.message.reply_text(f"❌ Admin2 Removed {uid}")


async def genkey(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if UPDATE_MODE and not is_admin(update.effective_user.id):
        return await update.message.reply_text("🚧 BOT IS UPDATING\nPLEASE WAIT 🎮⚡")

    if not is_admin(update.effective_user.id):
        return await update.message.reply_text("❌ Not allowed")

    key = str(uuid.uuid4())[:8].upper()
    KEYS[key] = 3600
    await update.message.reply_text(f"🔑 Key: `{key}`", parse_mode="Markdown")


async def redeem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if UPDATE_MODE and not is_admin(update.effective_user.id):
        return await update.message.reply_text("🚧 BOT IS UPDATING\nPLEASE WAIT 🎮⚡")

    uid = update.effective_user.id
    try:
        key = context.args[0].upper()
    except:
        return await update.message.reply_text("/redeem <key>")

    if key not in KEYS:
        return await update.message.reply_text("❌ Invalid key")

    USERS[uid] = int(time.time()) + KEYS[key]
    del KEYS[key]

    await update.message.reply_text("✅ Access Granted")


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id

    if UPDATE_MODE and not is_admin(uid):
        return await update.message.reply_text("🚧 BOT IS UPDATING\nPLEASE WAIT 🎮⚡")

    if not is_admin(uid):
        if uid not in USERS or USERS[uid] < time.time():
            return await update.message.reply_text("❌ No Access")

    try:
        target = context.args[0]
        duration = int(context.args[1])
    except:
        return await update.message.reply_text("Usage: /run target time")

    if duration > MAX_DURATION:
        return await update.message.reply_text(random.choice(SAVAGE_REPLIES))

    now = int(time.time())

    if not is_admin(uid):
        if uid in LAST_USED:
            rem = COOLDOWN - (now - LAST_USED[uid])
            if rem > 0:
                return await update.message.reply_text(f"⏳ Wait {rem}s")

    LAST_USED[uid] = now

    msg = await update.message.reply_text("💨 Starting...")

    for i in range(duration):
        await asyncio.sleep(1)
        p = int((i + 1) / duration * 100)
        bar = "█" * (p // 10) + "░" * (10 - p // 10)
        await msg.edit_text(f"⚡ SUCCESS ⚡\n{target}\n[{bar}] {p}%")

    await msg.edit_text("🎉 DONE")


async def cleanup(context):
    now = int(time.time())
    for u in list(USERS.keys()):
        if USERS[u] < now:
            del USERS[u]


# ✅ FIXED MAIN (NO ASYNC / NO asyncio.run)
def main():
    app = ApplicationBuilder().token("8460356033:AAEFsEyrQpTemTEdXNpQtvdH6BOAosOnvzE").build()

    # Auto approve main admin
    USERS[MAIN_ADMIN] = float("inf")

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("update", update_on))
    app.add_handler(CommandHandler("updateoff", update_off))
    app.add_handler(CommandHandler("admin2", admin2))
    app.add_handler(CommandHandler("genkey", genkey))
    app.add_handler(CommandHandler("redeem", redeem))
    app.add_handler(CommandHandler("run", run))

    # Safe job queue usage
    if app.job_queue:
        app.job_queue.run_repeating(cleanup, interval=60)

    print("Bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()
