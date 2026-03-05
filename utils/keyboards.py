from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_menu():
    """Asosiy menyu tugmalari."""
    keyboard = [
        [KeyboardButton(text="🔍 Qidiruv"), KeyboardButton(text="🧠 Testlar")],
        [KeyboardButton(text="👤 Profil"), KeyboardButton(text="🔗 Takliflar")],
        [KeyboardButton(text="💎 VIP Plan"), KeyboardButton(text="📚 Tibbiy Resurslar")]
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        input_field_placeholder="Quyidagilardan birini tanlang..."
    )

def get_admin_menu():
    """Admin menyu tugmalari."""
    keyboard = [
        [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="📣 Xabar yuborish")],
        [KeyboardButton(text="🆕 Termin qo'shish"), KeyboardButton(text="📁 Import DOCX")],
        [KeyboardButton(text="💎 VIP Boshqaruv"), KeyboardButton(text="➕ Admin qo'shish")],
        [KeyboardButton(text="📚 Kutubxona (Admin)"), KeyboardButton(text="🧠 Test Boshqaruvi")],
        [KeyboardButton(text="🔙 Asosiy menyu")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def get_cancel_button():
    """Bekor qilish tugmasi."""
    keyboard = [[KeyboardButton(text="🚫 Bekor qilish")]]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
