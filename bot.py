import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
    filters,
)
import json

# ============================================================
# CONFIG — REPLACE THESE 3 VALUES ONLY
# ============================================================

BOT_TOKEN = "8543195707:AAFqo54gha9hqik40-xbJHpVwsQUY8Q0s20"

CHANNEL_ID = -1003492298296
ADMIN_GROUP_ID = -1003367904624
DISCUSSION_GROUP_ID = -1003436331636


# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ============================================================
# /start command
# ============================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Send me your confession.\n\n"
        "✔ Completely anonymous\n"
        "✔ Admins review before posting\n\n"
        "Your identity is never revealed."
    )


# ============================================================
# Handle new confession (from user DM)
# ============================================================
async def receive_confession(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    # only private chats allowed
    if msg.chat.type != "private":
        return

    # Create unique payload for admin approval
    # payload contains message type + file_ids or text
    payload = {}

    if msg.text:
        payload["type"] = "text"
        payload["text"] = msg.text

    elif msg.photo:
        payload["type"] = "photo"
        payload["file_id"] = msg.photo[-1].file_id

    elif msg.video:
        payload["type"] = "video"
        payload["file_id"] = msg.video.file_id

    elif msg.voice:
        payload["type"] = "voice"
        payload["file_id"] = msg.voice.file_id

    elif msg.document:
        payload["type"] = "document"
        payload["file_id"] = msg.document.file_id

    elif msg.audio:
        payload["type"] = "audio"
        payload["file_id"] = msg.audio.file_id

    elif msg.sticker:
        payload["type"] = "sticker"
        payload["file_id"] = msg.sticker.file_id

    else:
        await msg.reply_text("⚠ I cannot process this message type.")
        return

    # Serialize message info
    data = json.dumps(payload)

    # Buttons for admin approval
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Approve", callback_data=f"approve|{data}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"reject|{data}")
        ]
    ])

    # Forward to admin group
    await context.bot.send_message(
        chat_id=ADMIN_GROUP_ID,
        text="📥 *New confession received for review:*",
        parse_mode="Markdown"
    )

    # send content preview
    if payload["type"] == "text":
        await context.bot.send_message(
            chat_id=ADMIN_GROUP_ID,
            text=payload["text"],
            reply_markup=keyboard
        )
    else:
        # send media preview
        file_type = payload["type"]
        file_id = payload["file_id"]

        if file_type == "photo":
            await context.bot.send_photo(
                ADMIN_GROUP_ID,
                file_id,
                caption="👆 Media content",
                reply_markup=keyboard
            )
        elif file_type == "video":
            await context.bot.send_video(
                ADMIN_GROUP_ID,
                file_id,
                caption="👆 Video content",
                reply_markup=keyboard
            )
        elif file_type == "voice":
            await context.bot.send_voice(
                ADMIN_GROUP_ID,
                file_id,
                caption="👆 Voice content",
                reply_markup=keyboard
            )
        elif file_type == "audio":
            await context.bot.send_audio(
                ADMIN_GROUP_ID,
                file_id,
                caption="👆 Audio content",
                reply_markup=keyboard
            )
        elif file_type == "document":
            await context.bot.send_document(
                ADMIN_GROUP_ID,
                file_id,
                caption="👆 Document",
                reply_markup=keyboard
            )
        elif file_type == "sticker":
            await context.bot.send_sticker(
                ADMIN_GROUP_ID,
                file_id,
                reply_markup=keyboard
            )

    await msg.reply_text("✅ Your confession has been sent for admin review.")


# ============================================================
# Admin: Approve or Reject
# ============================================================
async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    action, data = query.data.split("|", 1)
    payload = json.loads(data)

    if action == "reject":
        await query.edit_message_reply_markup(None)
        await query.edit_message_caption(
            caption="❌ *Rejected by admin*",
            parse_mode="Markdown"
        ) if query.message.caption else await query.edit_message_text(
            "❌ Rejected by admin"
        )
        return

    if action == "approve":
        file_type = payload["type"]

        # Post to channel anonymously
        if file_type == "text":
            await context.bot.send_message(
                chat_id=CHANNEL_ID,
                text=f"📌 *Anonymous Confession:*\n\n{payload['text']}",
                parse_mode="Markdown"
            )

        elif file_type == "photo":
            await context.bot.send_photo(
                chat_id=CHANNEL_ID,
                photo=payload["file_id"],
                caption="📸 Anonymous Photo",
                parse_mode="Markdown"
            )

        elif file_type == "video":
            await context.bot.send_video(
                chat_id=CHANNEL_ID,
                video=payload["file_id"],
                caption="🎥 Anonymous Video",
                parse_mode="Markdown"
            )

        elif file_type == "voice":
            await context.bot.send_voice(
                chat_id=CHANNEL_ID,
                voice=payload["file_id"],
                caption="🎙️ Anonymous Voice",
                parse_mode="Markdown"
            )

        elif file_type == "audio":
            await context.bot.send_audio(
                chat_id=CHANNEL_ID,
                audio=payload["file_id"],
                caption="🎵 Anonymous Audio",
                parse_mode="Markdown"
            )

        elif file_type == "document":
            await context.bot.send_document(
                chat_id=CHANNEL_ID,
                document=payload["file_id"],
                caption="📄 Anonymous Document",
                parse_mode="Markdown"
            )

        elif file_type == "sticker":
            await context.bot.send_sticker(
                chat_id=CHANNEL_ID,
                sticker=payload["file_id"]
            )

        # update admin message
        await query.edit_message_reply_markup(None)
        await query.edit_message_caption(
            caption="✅ *Approved & Posted*",
            parse_mode="Markdown"
        ) if query.message.caption else await query.edit_message_text(
            "✅ Approved & Posted"
        )
# ============================================================
# Anonymous Comment Forwarder
# ============================================================

comment_counter = 0   # auto numbering for anonymous comments

async def forward_anonymous_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global comment_counter

    if update.message is None:
        return

    msg = update.message

    # Detect if message is coming from channel discussion thread
    if msg.chat.type != "supergroup":
        return

    # Ensure the message is a reply to a channel post
    if not msg.is_topic_message:
        return

    # Extract text
    if not msg.text:
        return

    comment_counter += 1
    anon_id = comment_counter

    anonymous_text = f"💬 Anonymous Comment #{anon_id}\n\n{msg.text}"

    # Send to discussion group
    await context.bot.send_message(
        chat_id=DISCUSSION_GROUP_ID,
        text=anonymous_text
    )



# ============================================================
# Run bot
# ============================================================
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, receive_confession))
    app.add_handler(CallbackQueryHandler(admin_action))

    # 👇 Add this line
    app.add_handler(MessageHandler(filters.ALL & filters.ChatType.SUPERGROUP, forward_anonymous_comment))

    print("🤖 Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
