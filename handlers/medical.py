from aiogram import Router, types, F
from database.db_manager import db
from services.medical_service import medical_service
from config import FREE_SEARCH_LIMIT

router = Router()

import os
import speech_recognition as sr
from pydub import AudioSegment
from gtts import gTTS
from aiogram import Bot

# Speech recognizer instance
recognizer = sr.Recognizer()

@router.message(F.voice)
async def process_voice_search(message: types.Message, bot: Bot):
    """Ovozli xabarni matnga aylantirib qidirish."""
    # Create temp paths
    voice_ogg = f"data/voice_{message.from_user.id}.ogg"
    voice_wav = f"data/voice_{message.from_user.id}.wav"
    
    try:
        # Download file
        file_id = message.voice.file_id
        file = await bot.get_file(file_id)
        await bot.download_file(file.file_path, voice_ogg)
        
        # Convert OGG to WAV (standard for SpeechRecognition)
        audio = AudioSegment.from_ogg(voice_ogg)
        audio.export(voice_wav, format="wav")
        
        # Recognize
        with sr.AudioFile(voice_wav) as source:
            audio_data = recognizer.record(source)
            # Try Uzbek first, then Latin (English)
            try:
                text = recognizer.recognize_google(audio_data, language="uz-UZ")
            except:
                text = recognizer.recognize_google(audio_data, language="en-US")
        
        await message.answer(f"Ovozingiz matnga aylantirildi: `{text}`\nQidirishni boshlayman...", parse_mode="Markdown")
        
        # Reuse medical search logic
        await _perform_medical_search(message, text, bot)
        
    except Exception as e:
        await message.answer(f"Ovozni aniqlashda xatolik: {str(e)}")
    finally:
        # Cleanup temp files
        if os.path.exists(voice_ogg): os.remove(voice_ogg)
        if os.path.exists(voice_wav): os.remove(voice_wav)

@router.message(F.text == "🔍 Qidiruv")
async def cmd_search_help(message: types.Message):
    await message.answer(
        "🔍 **Medical Search**\n\n"
        "Tibbiy terminni lotin yoki o'zbek tilida:\n"
        "1️⃣ **Yozib yuboring** (Matnli qidiruv)\n"
        "2️⃣ **Ovozli yuboring** (Ovozli qidiruv) 🎙\n\n"
        "Bot darhol uning ta'rifi va lotincha talaffuzini taqdim etadi.",
        parse_mode="Markdown"
    )

@router.message(F.text)
async def process_text_search(message: types.Message, bot: Bot):
    await _perform_medical_search(message, message.text, bot)

async def _perform_medical_search(message: types.Message, query: str, bot: Bot):
    user_id = message.from_user.id
    user_data = db.get_user_data(user_id)
    
    if not user_data:
        await message.answer("Iltimos, avval /start buyrug'ini bering.")
        return

    is_vip = user_data[7]
    search_count = user_data[8]

    if not is_vip and search_count >= FREE_SEARCH_LIMIT:
        await message.answer("Bepul qidiruv limitlaringiz tugadi! 🛑\n/premium orqali VIP bo'ling.")
        return

    result = medical_service.search(query)
    
    if result:
        db.increment_search(user_id)
        
        # Bilingual result display
        response = (
            f"🔍 **{result['term_latin'].upper()}** | **{result['term_uzbek'].upper()}**\n"
            f"📁 **Soha:** #{result['category']}\n\n"
            f"📖 **Ta'rif (UZ):** {result['definition']}\n\n"
            f"🌐 **Etimologiya:** {result['etymology']}\n\n"
            f"🩺 **Klinik ahamiyati:** {result['clinical_significance']}\n"
        )
        
        # Audio Pronunciation (Latin)
        audio_path = f"data/pronounce_{result['id']}.mp3"
        try:
            # Generate speech for the Latin term
            tts = gTTS(text=result['term_latin'], lang='la')
            tts.save(audio_path)
            
            # Send result with audio
            await message.answer_audio(
                audio=types.FSInputFile(audio_path),
                caption=response,
                parse_mode="Markdown"
            )
        except Exception as e:
            await message.answer(response, parse_mode="Markdown")
        finally:
            if os.path.exists(audio_path): os.remove(audio_path)
            
    else:
        await message.answer("Afsuski, bu termin topilmadi. 🧐")
