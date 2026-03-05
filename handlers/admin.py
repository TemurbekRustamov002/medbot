from aiogram import Router, types, F, Bot
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db_manager import db
from config import ADMIN_ID
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from utils.keyboards import get_admin_menu, get_main_menu, get_cancel_button
import asyncio

router = Router()

class AdminStates(StatesGroup):
    waiting_for_broadcast_msg = State()
    waiting_for_vip_id = State()
    waiting_for_term_data = State()
    waiting_for_docx = State()
    waiting_for_admin_id = State()
    waiting_for_vip_action_id = State()
    waiting_for_book_title = State()
    waiting_for_book_author = State()
    waiting_for_book_description = State()
    waiting_for_book_file = State()
    waiting_for_quiz_id = State()
    waiting_for_quiz_data = State()
    waiting_for_book_delete_id = State()

@router.message(Command("admin"))
async def cmd_admin(message: types.Message):
    """Admin panelga kirish."""
    if not db.is_admin(message.from_user.id):
        await message.answer("Sizda ushbu bo'limga kirish huquqi yo'q. 🛑")
        return
    
    await message.answer(
        "🛠 **Admin Panel**\n\n"
        "Boshqaruv elementlaridan foydalaning:",
        reply_markup=get_admin_menu(),
        parse_mode="Markdown"
    )

@router.message(F.text == "📊 Statistika")
async def admin_stats(message: types.Message):
    if not db.is_admin(message.from_user.id): return
    # ... stats logic
    
    total, vip, searches = db.get_stats()
    await message.answer(
        "📊 **Bot Statistikasi**\n\n"
        f"👥 Umumiy foydalanuvchilar: **{total}**\n"
        f"💎 VIP foydalanuvchilar: **{vip}**\n"
        f"🔍 Umumiy qidiruvlar: **{searches}**",
        parse_mode="Markdown"
    )

@router.message(F.text == "🔙 Asosiy menyu")
async def back_to_main(message: types.Message):
    await message.answer("Siz asosiy menyuga qaytdingiz.", reply_markup=get_main_menu())

# --- Broadcast Logic ---

@router.message(F.text == "📣 Xabar yuborish")
async def start_broadcast(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    
    await message.answer(
        "📣 Foydalanuvchilarga yubormoqchi bo'lgan xabaringizni kiriting:",
        reply_markup=get_cancel_button()
    )
    await state.set_state(AdminStates.waiting_for_broadcast_msg)

@router.message(StateFilter(AdminStates.waiting_for_broadcast_msg))
async def process_broadcast(message: types.Message, state: FSMContext, bot: Bot):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Xabar yuborish bekor qilindi.", reply_markup=get_admin_menu())
        return

    users = db.get_all_users()
    count = 0
    await message.answer(f"Xabar yuborish boshlandi... (Jami: {len(users)})")
    
    for user in users:
        try:
            # We copy the message to preserve formatting and media
            await bot.copy_message(chat_id=user[0], from_chat_id=message.chat.id, message_id=message.message_id)
            count += 1
            await asyncio.sleep(0.05) # Prevent Telegram limits
        except Exception:
            pass
            
    await state.clear()
    await message.answer(f"Xabar muvaffaqiyatli yuborildi! ✅\nQabul qildi: **{count}** kishi.", reply_markup=get_admin_menu(), parse_mode="Markdown")

# --- VIP Logic ---

@router.message(F.text == "💎 VIP Boshqaruv")
async def start_vip_management(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    
    vips = db.get_vip_users()
    if not vips:
        msg = "💎 Hozirda VIP foydalanuvchilar mavjud emas."
    else:
        msg = "💎 **VIP Foydalanuvchilar Ro'yxati:**\n\n"
        for i, v in enumerate(vips, 1):
            msg += f"{i}. `{v[0]}` - {v[1]} (@{v[2]})\n⏳ Muddat: {v[3]}\n\n"
    
    msg += "\n🆘 VIP berish (30 kun) yoki bekor qilish uchun foydalanuvchi **ID raqamini** yuboring:"
    await message.answer(msg, reply_markup=get_cancel_button(), parse_mode="Markdown")
    await state.set_state(AdminStates.waiting_for_vip_action_id)

@router.message(StateFilter(AdminStates.waiting_for_vip_action_id))
async def process_vip_action(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return

    if not message.text.isdigit():
        await message.answer("Iltimos, faqat raqamlardan iborat ID kiriting:")
        return

    user_id = int(message.text)
    user = db.get_user_data(user_id)
    
    if not user:
        await message.answer("Xatolik! Foydalanuvchi topilmadi.", reply_markup=get_admin_menu())
        await state.clear()
        return

    # Toggle VIP: if already VIP, remove. If not, add 30 days.
    is_now_vip = not bool(user[7])
    success = db.set_vip(user_id, status=is_now_vip, days=30)
    
    if success:
        status_text = "berildi (30 kun)" if is_now_vip else "olib tashlandi"
        await message.answer(f"ID: `{user_id}` uchun VIP status {status_text}! ✅", reply_markup=get_admin_menu(), parse_mode="Markdown")
    else:
        await message.answer("Xatolik yuz berdi.", reply_markup=get_admin_menu())
    
    await state.clear()

# --- Term Management ---

@router.message(F.text == "🆕 Termin qo'shish")
async def start_add_term(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    
    msg = (
        "🆕 **Bilingual Termin Qo'shish**\n\n"
        "Iltimos, formatga rioya qiling:\n"
        "`term_lat | term_uz | definition | etymology | clinical | pronunciation | category` \n\n"
        "**Misol:**\n"
        "`tachycardia | Taxikardiya | Yurak urishi... | Latin... | Klinik... | /taki/ | Cardiology`"
    )
    await message.answer(msg, reply_markup=get_cancel_button(), parse_mode="Markdown")
    await state.set_state(AdminStates.waiting_for_term_data)

@router.message(F.text == "📁 Import DOCX")
async def start_docx_import(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    await message.answer("📁 Iltimos, lug'at faylini (.docx formatda) yuboring:", reply_markup=get_cancel_button())
    await state.set_state(AdminStates.waiting_for_docx)

@router.message(StateFilter(AdminStates.waiting_for_docx), F.document)
async def process_docx_import(message: types.Message, state: FSMContext, bot: Bot):
    import docx
    import os
    
    doc_path = f"data/import_{message.from_user.id}.docx"
    try:
        file_id = message.document.file_id
        file = await bot.get_file(file_id)
        await bot.download_file(file.file_path, doc_path)
        
        doc = docx.Document(doc_path)
        count = 0
        
        # Simple parser for tables
        for table in doc.tables:
            for row in table.rows:
                cells = [c.text.strip() for c in row.cells]
                if len(cells) >= 2:
                    term_lat = cells[0]
                    term_uz = cells[1]
                    definition = cells[2] if len(cells) > 2 else "Tavsif yo'q"
                    db.add_term(term_lat, term_uz, definition, "", "", "", "Imported")
                    count += 1
        
        await message.answer(f"✅ Import yakunlandi! **{count}** ta termin qo'shildi.", reply_markup=get_admin_menu())
        await state.clear()
    except Exception as e:
        await message.answer(f"Xatolik: {str(e)}")
    finally:
        if os.path.exists(doc_path): os.remove(doc_path)

@router.message(StateFilter(AdminStates.waiting_for_term_data))
async def process_add_term(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return

    try:
        parts = [p.strip() for p in message.text.split("|")]
        if len(parts) < 3:
            await message.answer("Xato format! Kamida term_lat, term_uz va definition bo'lishi kerak.")
            return
        
        # Filling empty parts with empty strings to match add_term signature
        while len(parts) < 7:
            parts.append("")
        
        success = db.add_term(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[6] or "General")
        
        if success:
            await message.answer(f"✅ **{parts[0]}** termini bazaga qo'shildi!", reply_markup=get_admin_menu())
            await state.clear()
        else:
            await message.answer("Xatolik yuz berdi.")
    except Exception as e:
        await message.answer(f"Xatolik: {str(e)}")
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return
# --- New Admin Logic ---

@router.message(F.text == "➕ Admin qo'shish")
async def start_add_admin(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    
    await message.answer(
        "➕ Yangi admin tayinlash uchun uning **Telegram ID** raqamini kiriting:",
        reply_markup=get_cancel_button()
    )
    await state.set_state(AdminStates.waiting_for_admin_id)

@router.message(StateFilter(AdminStates.waiting_for_admin_id))
async def process_add_admin(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return

    if not message.text.isdigit():
        await message.answer("Iltimos, faqat raqamlardan iborat ID kiriting:")
        return

    admin_id = int(message.text)
    success = db.set_admin(admin_id, status=True)
    
    if success:
        await message.answer(f"ID: `{admin_id}` yangi admin sifatida tayinlandi! ✅", reply_markup=get_admin_menu(), parse_mode="Markdown")
    else:
        await message.answer("Xatolik! Foydalanuvchi ma'lumotlar bazasida mavjud emas. Avval bot dan ro'yxatdan o'tishi shart.", reply_markup=get_admin_menu())
    
    await state.clear()

# --- Library Admin Logic ---

@router.message(F.text == "📚 Kutubxona (Admin)")
async def start_library_management(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    
    books = db.get_library()
    if not books:
        msg = "📚 Hozirda kutubxonada kitoblar mavjud emas."
    else:
        msg = "📚 **Mavjud Kitoblar Ro'yxati:**\n\n"
        for b in books[:15]:
            msg += f"ID: `{b['id']}` | {b['title']} - {b['author']}\n"
        if len(books) > 15: msg += f"\n...va yana {len(books)-15} ta."
    
    msg += "\n\n➕ Yangi qo'shish uchun `➕` tugmasini bosing yoki o'chirish uchun **ID** raqamini yuboring."
    
    kb = [
        [KeyboardButton(text="➕ Yangi Kitob Qo'shish")],
        [KeyboardButton(text="🔙 Admin Panel")]
    ]
    await message.answer(msg, reply_markup=ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True), parse_mode="Markdown")
    await state.set_state(AdminStates.waiting_for_book_delete_id)

@router.message(StateFilter(AdminStates.waiting_for_book_delete_id))
async def process_book_delete(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return
    if message.text == "🔙 Admin Panel":
        await state.clear()
        await cmd_admin(message)
        return

    if message.text.isdigit():
        success = db.delete_library_item(int(message.text))
        if success:
            await message.answer(f"✅ Kitob (ID: {message.text}) o'chirildi!", reply_markup=get_admin_menu())
            await state.clear()
        else:
            await message.answer("Kitob topilmadi.")
    elif message.text == "➕ Yangi Kitob Qo'shish":
        await start_add_book_flow(message, state)
    else:
        await message.answer("ID faqat raqamlardan iborat bo'lishi kerak.")

@router.message(F.text == "➕ Yangi Kitob Qo'shish")
async def start_add_book_flow(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    await message.answer("📚 Kitob **nomini** kiriting:", reply_markup=get_cancel_button())
    await state.set_state(AdminStates.waiting_for_book_title)

@router.message(StateFilter(AdminStates.waiting_for_book_title))
async def process_book_title(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return
    await state.update_data(title=message.text)
    await message.answer("👤 Kitob **muallifini** kiriting:", reply_markup=get_cancel_button())
    await state.set_state(AdminStates.waiting_for_book_author)

@router.message(StateFilter(AdminStates.waiting_for_book_author))
async def process_book_author(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return
    await state.update_data(author=message.text)
    await message.answer("📝 Kitob haqida **qisqacha tavsif** yuboring:", reply_markup=get_cancel_button())
    await state.set_state(AdminStates.waiting_for_book_description)

@router.message(StateFilter(AdminStates.waiting_for_book_description))
async def process_book_description(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return
    await state.update_data(description=message.text)
    await message.answer("📄 Endi kitob faylini (PDF yoki Docx) yuboring:", reply_markup=get_cancel_button())
    await state.set_state(AdminStates.waiting_for_book_file)

@router.message(StateFilter(AdminStates.waiting_for_book_file), F.document)
async def process_book_file(message: types.Message, state: FSMContext):
    data = await state.get_data()
    title = data['title']
    author = data['author']
    description = data['description']
    
    success = db.add_to_library(title, author, description, "Medicine", message.document.file_id)
    if success:
        await message.answer(f"✅ Kitob '{title}' kutubxonaga qo'shildi!", reply_markup=get_admin_menu())
    else:
        await message.answer("Xatolik yuz berdi.", reply_markup=get_admin_menu())
    await state.clear()
# --- Quiz Admin Logic ---

@router.message(F.text == "🧠 Test Boshqaruvi")
async def start_quiz_management(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    
    quizzes = db.get_quizzes()
    if not quizzes:
        msg = "🧠 Hozirda birorta ham test mavjud emas."
    else:
        msg = "🧠 **Mavjud Testlar Ro'yxati:**\n\n"
        for q in quizzes[:10]: # Limit to first 10 for clarity
            msg += f"ID: `{q['id']}` | {q['question'][:40]}...\n"
        if len(quizzes) > 10: msg += f"\n...and {len(quizzes)-10} more."
    
    msg += "\n\n➕ Yangi test qo'shish uchun `🆕` tugmasini bosing yoki o'chirish uchun **ID raqamini** yuboring."
    
    # Simple nested keyboard for quiz actions
    kb = [
        [KeyboardButton(text="➕ Yangi Test Qo'shish")],
        [KeyboardButton(text="🔙 Admin Panel")]
    ]
    await message.answer(msg, reply_markup=ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True), parse_mode="Markdown")
    await state.set_state(AdminStates.waiting_for_quiz_id)

@router.message(F.text == "➕ Yangi Test Qo'shish")
async def start_add_quiz(message: types.Message, state: FSMContext):
    if not db.is_admin(message.from_user.id): return
    msg = (
        "🆕 **Yangi Test Qo'shish**\n\n"
        "Iltimos, formatga rioya qiling:\n"
        "`Kategoriya | Savol | A | B | C | D | To'g'ri(A/B/C/D) | Tushuntirish` \n\n"
        "**Misol:**\n"
        "`Anatomiya | Inson tanasida nechta suyak bor? | 200 | 206 | 210 | 220 | B | Voyaga yetgan insonda 206 ta.`"
    )
    await message.answer(msg, reply_markup=get_cancel_button(), parse_mode="Markdown")
    await state.set_state(AdminStates.waiting_for_quiz_data)

@router.message(F.text == "🔙 Admin Panel")
async def back_to_admin(message: types.Message, state: FSMContext):
    await state.clear()
    await cmd_admin(message)

@router.message(StateFilter(AdminStates.waiting_for_quiz_id))
async def process_quiz_delete(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return

    if message.text == "🔙 Admin Panel":
        await state.clear()
        await cmd_admin(message)
        return

    if message.text.isdigit():
        success = db.delete_quiz(int(message.text))
        if success:
            await message.answer(f"✅ Test (ID: {message.text}) o'chirildi!", reply_markup=get_admin_menu())
            await state.clear()
        else:
            await message.answer("Test topilmadi.")
    elif message.text == "➕ Yangi Test Qo'shish":
        await start_add_quiz(message, state)
    else:
        await message.answer("ID faqat raqamlardan iborat bo'lishi kerak.")

@router.message(StateFilter(AdminStates.waiting_for_quiz_data))
async def process_add_quiz(message: types.Message, state: FSMContext):
    if message.text == "🚫 Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=get_admin_menu())
        return

    try:
        p = [i.strip() for i in message.text.split("|")]
        if len(p) < 7:
            await message.answer("Xato format! Kamida Kategoriya, Savol, 4 variant va to'g'ri javob kerak.")
            return
        
        explanation = p[7] if len(p) > 7 else "Tushuntirish yo'q."
        success = db.add_quiz(p[0], p[1], p[2], p[3], p[4], p[5], p[6].upper(), explanation)
        
        if success:
            await message.answer(f"✅ Yangi test '{p[1][:20]}...' qo'shildi!", reply_markup=get_admin_menu())
            await state.clear()
        else:
            await message.answer("Xatolik yuz berdi.")
    except Exception as e:
        await message.answer(f"Xatolik: {str(e)}")
