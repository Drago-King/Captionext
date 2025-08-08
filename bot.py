import os
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID"))

bot = Client("rename_caption_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

@bot.on_message(filters.private & filters.document | filters.video)
async def handle_file(client, message: Message):
    if message.from_user.id != OWNER_ID:
        await message.reply("❌ This feature is only available to the bot owner.")
        return

    file_name = message.document.file_name if message.document else message.video.file_name
    file_size = message.document.file_size if message.document else message.video.file_size
    caption = os.path.splitext(file_name)[0]

    buttons = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("✏ Rename", callback_data=f"rename|{file_name}")],
            [InlineKeyboardButton("📝 Edit Caption", callback_data=f"edit_caption|{caption}")],
            [InlineKeyboardButton("✅ Send As-Is", callback_data=f"send|{file_name}|{caption}")],
        ]
    )

    await message.reply(f"📂 File: {file_name}
💾 Size: {round(file_size / 1024**2, 2)} MB

🧠 Extracted Caption:
{caption}",
                        reply_markup=buttons)

@bot.on_callback_query()
async def handle_callback(client, callback_query):
    data = callback_query.data.split("|")
    action = data[0]
    file_name = data[1]
    caption = data[2] if len(data) > 2 else ""

    if action == "rename":
        await callback_query.message.reply("✏ Send the new file name (with extension):")
        return

    if action == "edit_caption":
        await callback_query.message.reply("📝 Send the new caption:")
        return

    if action == "send":
        file_id = callback_query.message.reply_to_message.document.file_id             if callback_query.message.reply_to_message.document else callback_query.message.reply_to_message.video.file_id

        await client.send_document(
            chat_id=callback_query.message.chat.id,
            document=file_id,
            file_name=file_name,
            caption=caption
        )
        await callback_query.message.reply("✅ File sent successfully!")
        return

bot.run()
