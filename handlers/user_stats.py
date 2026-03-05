from aiogram import Router, types, F
from aiogram.filters import Command
from database.db_manager import db
from config import FREE_SEARCH_LIMIT

router = Router()

@router.message(F.text == "👤 Profil")
@router.message(Command("profile"))
async def cmd_profile(message: types.Message):
    user_id = message.from_user.id
    user_data = db.get_user_data(user_id)
    
    if not user_data:
        await message.answer("Siz hali ro'yxatdan o'tmadingiz. /start buyrug'ini bering.")
        return

    # Real DB indexes: 7: is_vip, 8: search_count, 11: vip_expiry, 13: referral_count
    first_name = user_data[2]
    last_name = user_data[3]
    university = user_data[5]
    
    # Senior VIP check
    is_active_vip = db.check_vip_status(user_id)
    status_label = "💎 VIP" if is_active_vip else "🆓 Bepul"
    expiry_label = f"\n⏳ **Tugash muddati:** `{user_data[11]}`" if is_active_vip else ""

    # Qolgan qidiruvlar: index 8 is search_count
    total_searches_left = max(0, FREE_SEARCH_LIMIT - user_data[8]) if not is_active_vip else "Cheksiz"
    referrals = user_data[13]

    profile_text = (
        "👤 **Sizning Profilingiz**\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 **F.I.SH:** {first_name} {last_name}\n"
        f"🎓 **OTM:** {university}\n"
        f"🌟 **Holat:** {status_label}{expiry_label}\n"
        f"🔍 **Qolgan qidiruvlar:** `{total_searches_left}`\n"
        f"👥 **Taklif qilinganlar:** `{referrals}` kishi\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )

    if not is_active_vip:
        profile_text += "\n🚀 VIP tarifga o'tish uchun quyidagi tugmani bosing yoki /premium yozing."

    await message.answer(profile_text, parse_mode="Markdown")

@router.message(F.text == "🔗 Takliflar")
async def cmd_referral(message: types.Message):
    user_id = message.from_user.id
    # Bot username'ni dinamik ravishda olamiz (Senior yondashuv)
    bot_info = await message.bot.get_me()
    referral_link = f"https://t.me/{bot_info.username}?start={user_id}"
    
    # Senior QR Code Generation logic
    import qrcode
    import io
    from aiogram.types import BufferedInputFile
    
    # QR Code yaratish
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(referral_link)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Image ni xotiraga (buffer) saqlash
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    
    photo = BufferedInputFile(img_byte_arr.read(), filename=f"referral_qr_{user_id}.png")
    
    caption = (
        "📱 **Bot QR Code**\n\n"
        f"🔗 **Link:** {referral_link}\n"
        f"👤 **Username:** @{bot_info.username}\n\n"
        "QR code orqali botga ulanish yoki do'stlaringizga ulashish mumkin. 🚀"
    )
    
    await message.answer_photo(photo=photo, caption=caption, parse_mode="Markdown")
    
    # Matnli xabarni ham saqlab qolamiz (nusxa olish qulay bo'lishi uchun)
    msg = (
        "🔗 **Sizning shaxsiy referal havolangiz:**\n\n"
        f"`{referral_link}`\n\n"
        "🎁 **Har bir taklif uchun:** +5 ta bepul qidiruv!"
    )
    await message.answer(msg, parse_mode="Markdown")

@router.message(F.text == "💎 VIP Plan")
@router.message(Command("premium"))
async def cmd_premium(message: types.Message):
    user_id = message.from_user.id
    await message.answer(
        "💎 **Smart Medical Assistant VIP**\n\n"
        "VIP tarif afzalliklari:\n"
        "✅ Cheksiz tibbiy qidiruvlar\n"
        "✅ Terminlarning lotincha audio talaffuzi\n"
        "✅ Barcha murakkab testlar to'plami\n"
        "✅ PDF shaklidagi darsliklar (tez kunda)\n"
        "🎁 +5 qo'shimcha qidiruv har bir taklif uchun\n\n"
        "👇 **Sizning Telegram ID raqamingiz:**\n"
        f"`{user_id}`\n\n"
        "Tarifni faollashtirish uchun ushbu ID raqamingizni admin ga yuboring: @SmartMedAdmin",
        parse_mode="Markdown"
    )
