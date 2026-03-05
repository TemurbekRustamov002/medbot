from aiogram import Router, types, F
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db_manager import db
from config import FREE_SEARCH_LIMIT
from utils.keyboards import get_main_menu

router = Router()

class Registration(StatesGroup):
    waiting_for_first_name = State()
    waiting_for_last_name = State()
    waiting_for_age = State()
    waiting_for_university = State()

@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    # Deep link orqali kelgan referal ID ni olish
    args = message.text.split()
    referrer_id = None
    if len(args) > 1 and args[1].isdigit():
        ref_id = int(args[1])
        # O'z-o'zini taklif qilishni oldini olish
        if ref_id != message.from_user.id:
            referrer_id = ref_id

    user_data = db.get_user_data(message.from_user.id)
    if user_data:
        await message.answer(
            f"Xush kelibsiz qaytganingiz bilan, **{user_data[2]}**!\n\n"
            f"Sizda **{max(0, FREE_SEARCH_LIMIT - user_data[8])}** ta bepul qidiruv qoldi.\n"
            "Termin so'rash uchun shunchaki yozing yoki menyudan foydalaning.",
            reply_markup=get_main_menu(),
            parse_mode="Markdown"
        )
        return

    await state.update_data(referrer_id=referrer_id) # Referrer ID ni saqlab qo'yamiz
    await message.answer(
        "Assalomu alaykum! **Smart Medical Assistant** botiga xush kelibsiz.\n\n"
        "To'liq xizmatlardan foydalanish uchun ro'yxatdan o'ting.\n"
        "Iltimos, **Ismingizni** kiriting:",
        parse_mode="Markdown"
    )
    await state.set_state(Registration.waiting_for_first_name)

@router.message(StateFilter(Registration.waiting_for_first_name))
async def process_first_name(message: types.Message, state: FSMContext):
    await state.update_data(first_name=message.text)
    await message.answer("Rahmat! Endi **Familiyangizni** kiriting:")
    await state.set_state(Registration.waiting_for_last_name)

@router.message(StateFilter(Registration.waiting_for_last_name))
async def process_last_name(message: types.Message, state: FSMContext):
    await state.update_data(last_name=message.text)
    await message.answer("Yoshingizni kiriting:")
    await state.set_state(Registration.waiting_for_age)

@router.message(StateFilter(Registration.waiting_for_age))
async def process_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Iltimos, yoshingizni faqat sonlarda kiriting:")
        return
    await state.update_data(age=int(message.text))
    await message.answer("Qaysi universitetda o'qiysiz?")
    await state.set_state(Registration.waiting_for_university)

@router.message(StateFilter(Registration.waiting_for_university))
async def process_university(message: types.Message, state: FSMContext):
    data = await state.get_data()
    user_id = message.from_user.id
    username = message.from_user.username
    referrer_id = data.get('referrer_id')
    
    db.add_user(
        user_id=user_id,
        username=username,
        first_name=data['first_name'],
        last_name=data['last_name'],
        age=data['age'],
        university=message.text,
        referrer_id=referrer_id
    )
    
    await state.clear()
    await message.answer(
        "Tabriklaymiz! Siz muvaffaqiyatli ro'yxatdan o'tdingiz.\n\n"
        "Endi siz tibbiy terminlarni qidirishingiz mumkin. "
        f"Sizda **{FREE_SEARCH_LIMIT}** ta bepul qidiruv imkoniyati bor.\n\n"
        "🔍 Qidirishni boshlash uchun quyidagi menyudan foydalaning yoki biror termin (masalan: *Tachycardia*) yuboring.",
        reply_markup=get_main_menu(),
        parse_mode="Markdown"
    )
