from aiogram import Router, types, F, Bot
from aiogram.filters import Command
from database.db_manager import db
from utils.keyboards import get_main_menu

router = Router()

@router.message(F.text == "📚 Tibbiy Resurslar")
async def show_library(message: types.Message):
    books = db.get_library()
    bot_info = await message.bot.get_me()
    if not books:
        await message.answer("📚 Hozirda kutubxonada kitoblar mavjud emas. Tezp orada qo'shiladi!")
        return
    
    msg = "📚 **Tibbiy Resurslar (Kutubxona)**\n\nYuklab olish uchun kitob nomini bosing:\n\n"
    # For simplicity, we send individual messages with books if they are few, 
    # or a list. Better to send them as separate documents or with download buttons.
    # Let's send a list and then if they send the ID we send the file.
    
    for b in books:
        description = b.get('description', 'Tavsif yo\'q.')
        caption = (
            f"📘 **Kitob:** {b['title']}\n"
            f"👤 **Muallif:** {b['author']}\n"
            f"📝 **Tavsif:** {description}\n\n"
            f"🔗 @{bot_info.username} orqali yuklab olindi."
        )
        
        await message.bot.send_document(
            chat_id=message.chat.id,
            document=b['file_id'],
            caption=caption,
            parse_mode="Markdown"
        )

@router.message(Command("library"))
async def cmd_library(message: types.Message):
    await show_library(message)
