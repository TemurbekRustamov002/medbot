from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.db_manager import db
from utils.keyboards import get_main_menu

router = Router()

class QuizStates(StatesGroup):
    answering = State()

@router.message(F.text == "🧠 Testlar")
async def start_quiz_session(message: types.Message, state: FSMContext):
    # Get 3 random quizzes for now to test
    quizzes = db.get_random_quizzes(limit=3)
    if not quizzes:
        await message.answer("🧠 Hozircha testlar bazasi bo'sh. Tezp orada qo'shiladi!")
        return
    
    await state.update_data(quizzes=quizzes, current_index=0, score=0)
    await send_next_question(message, state)

async def send_next_question(message: types.Message, state: FSMContext):
    data = await state.get_data()
    index = data['current_index']
    quizzes = data['quizzes']
    
    if index >= len(quizzes):
        # End of quiz
        score = data['score']
        status_txt = "Ajoyib natija! 🌟" if score == len(quizzes) else "Yaxshi, yana bir bor urinib ko'ring! 💪"
        await message.answer(
            f"🎯 **Test yakunlandi!**\n\n"
            f"✅ To'g'ri javoblar: **{score}/{len(quizzes)}**\n"
            f"{status_txt}",
            reply_markup=get_main_menu()
        )
        await state.clear()
        return

    q = quizzes[index]
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text=f"A) {q['option_a']}", callback_data="quiz_A"))
    builder.row(types.InlineKeyboardButton(text=f"B) {q['option_b']}", callback_data="quiz_B"))
    builder.row(types.InlineKeyboardButton(text=f"C) {q['option_c']}", callback_data="quiz_C"))
    builder.row(types.InlineKeyboardButton(text=f"D) {q['option_d']}", callback_data="quiz_D"))
    
    msg = (
        f"📝 **Savol {index+1}/{len(quizzes)}:**\n\n"
        f"**{q['question']}**"
    )
    
    await message.answer(msg, reply_markup=builder.as_markup(), parse_mode="Markdown")
    await state.set_state(QuizStates.answering)

@router.callback_query(QuizStates.answering, F.data.startswith("quiz_"))
async def handle_quiz_answer(callback: types.CallbackQuery, state: FSMContext):
    selected_option = callback.data.split("_")[1]
    data = await state.get_data()
    index = data['current_index']
    quizzes = data['quizzes']
    q = quizzes[index]
    
    correct = q['correct_option'].upper()
    score = data['score']
    
    if selected_option == correct:
        score += 1
        result_text = "✅ **To'g'ri!**"
    else:
        result_text = f"❌ **Noto'g'ri.** To'g'ri javob: **{correct}**"
    
    explanation = f"\n\n💡 **Tushuntirish:** {q['explanation']}" if q['explanation'] != "No explanation" else ""
    
    await callback.message.edit_text(
        f"{callback.message.text}\n\n{result_text}{explanation}",
        parse_mode="Markdown"
    )
    
    await state.update_data(current_index=index + 1, score=score)
    # Pause for a bit or wait for another "Next" button? 
    # Let's add a "Next" button for better UX.
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Keyingi savol ➡️", callback_data="quiz_next"))
    await callback.message.edit_reply_markup(reply_markup=builder.as_markup())

@router.callback_query(QuizStates.answering, F.data == "quiz_next")
async def next_quiz_question(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.delete()
    await send_next_question(callback.message, state)
