import sqlite3
import logging
from config import DB_PATH

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.db_path = DB_PATH
        self._init_db()

    def _init_db(self):
        """Ma'lumotlar bazasini yaratish va jadvallarni sozlash."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Users table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT,
                        first_name TEXT,
                        last_name TEXT,
                        age INTEGER,
                        university TEXT,
                        registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_vip BOOLEAN DEFAULT 0,
                        is_admin BOOLEAN DEFAULT 0,
                        vip_expiry TIMESTAMP,
                        search_count INTEGER DEFAULT 0,
                        last_search_date TIMESTAMP,
                        referrer_id INTEGER,
                        referral_count INTEGER DEFAULT 0,
                        FOREIGN KEY (referrer_id) REFERENCES users(user_id)
                    )
                """)
                
                # Library table (Updated with Description)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS library (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT,
                        author TEXT,
                        description TEXT,
                        category TEXT,
                        file_id TEXT,
                        added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Quizzes table (New Professional Version)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS quizzes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT,
                        question TEXT,
                        option_a TEXT,
                        option_b TEXT,
                        option_c TEXT,
                        option_d TEXT,
                        correct_option TEXT, -- 'A', 'B', 'C', or 'D'
                        explanation TEXT,
                        added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Search history table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS search_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        query TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users(user_id)
                    )
                """)

                # Medical terms table (REFACTORED for Bilingual and Audio Support)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS medical_terms (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        term_latin TEXT,
                        term_uzbek TEXT,
                        definition TEXT,
                        etymology TEXT,
                        clinical_significance TEXT,
                        pronunciation TEXT,
                        category TEXT,
                        added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Add indexes for speed (Senior performance polish)
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_term_latin ON medical_terms(term_latin)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_term_uzbek ON medical_terms(term_uzbek)")
                
                conn.commit()
        except Exception as e:
            logger.error(f"Ma'lumotlar bazasini init qilib bo'lmadi: {e}")

    def add_user(self, user_id, username, first_name, last_name, age, university, referrer_id=None):
        """Yangi foydalanuvchini qo'shish (Referal bilan)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR IGNORE INTO users (user_id, username, first_name, last_name, age, university, referrer_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (user_id, username, first_name, last_name, age, university, referrer_id)
                )
                conn.commit()
                if referrer_id:
                    self.add_referral_reward(referrer_id)
                return True
        except Exception as e:
            logger.error(f"Foydalanuvchi qo'shib bo'lmadi: {e}")
            return False

    def add_referral_reward(self, referrer_id):
        """Referal uchun mukofot berish (Limitlarni oshirish)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Har bir referal uchun search_count ni -5 ga kamaytiramiz (bonus sifatida).
                # Bu foydalanuvchiga 5 ta qo'shimcha bepul qidiruv beradi.
                cursor.execute(
                    "UPDATE users SET referral_count = referral_count + 1, search_count = search_count - 5 WHERE user_id = ?",
                    (referrer_id,)
                )
                conn.commit()
        except Exception as e:
            logger.error(f"Referal reward error: {e}")

    def get_user_data(self, user_id):
        """Foydalanuvchi ma'lumotlarini olish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
                return cursor.fetchone()
        except Exception as e:
            logger.error(f"Foydalanuvchi ma'lumotlarini olib bo'lmadi: {e}")
            return None

    def get_all_users(self):
        """Barcha foydalanuvchilarni olish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT user_id FROM users")
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Barcha foydalanuvchilarni olib bo'lmadi: {e}")
            return []

    def get_stats(self):
        """Umumiy statistikani olish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM users")
                total_users = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM users WHERE is_vip = 1")
                total_vip = cursor.fetchone()[0]
                cursor.execute("SELECT SUM(search_count) FROM users")
                total_searches = cursor.fetchone()[0] or 0
                return total_users, total_vip, total_searches
        except Exception as e:
            logger.error(f"Statistikani olib bo'lmadi: {e}")
            return 0, 0, 0

    def set_vip(self, user_id, status=True, days=30):
        """Foydalanuvchiga muayyan muddatga VIP maqomini berish yoki olib tashlash."""
        from datetime import datetime, timedelta
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                if status:
                    expiry = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
                    cursor.execute("UPDATE users SET is_vip = 1, vip_expiry = ? WHERE user_id = ?", (expiry, user_id))
                else:
                    cursor.execute("UPDATE users SET is_vip = 0, vip_expiry = NULL WHERE user_id = ?", (user_id,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"VIP status error: {e}")
            return False

    def get_vip_users(self):
        """Barcha VIP foydalanuvchilar ro'yxati (ID, Name, Expiry)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT user_id, first_name, username, vip_expiry FROM users WHERE is_vip = 1")
                return cursor.fetchall()
        except: return []

    def check_vip_status(self, user_id):
        """VIP muddati o'tmaganmi yoki yo'q tekshirish."""
        from datetime import datetime
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT is_vip, vip_expiry FROM users WHERE user_id = ?", (user_id,))
                res = cursor.fetchone()
                if not res or not res[0]: return False
                
                if res[1]:
                    expiry_date = datetime.strptime(res[1], '%Y-%m-%d %H:%M:%S')
                    if datetime.now() > expiry_date:
                        # Muddat tugagan, statusni o'chirib qo'yamiz
                        self.set_vip(user_id, status=False)
                        return False
                return True
        except: return False

    def add_to_library(self, title, author, description, category, file_id):
        """Kutubxonaga yangi resurs qo'shish (Tavsif bilan)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO library (title, author, description, category, file_id) VALUES (?, ?, ?, ?, ?)", 
                    (title, author, description, category, file_id)
                )
                conn.commit()
                return True
        except: return False

    def get_library(self, category=None):
        """Kutubxona resurslarini kategoriya bo'yicha olish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                if category:
                    cursor.execute("SELECT * FROM library WHERE category = ?", (category,))
                else:
                    cursor.execute("SELECT * FROM library")
                return [dict(row) for row in cursor.fetchall()]
        except: return []

    def delete_library_item(self, item_id):
        """Kutubxonadagi kitobni o'chirish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM library WHERE id = ?", (item_id,))
                conn.commit()
                return cursor.rowcount > 0
        except: return False

    def add_quiz(self, category, question, a, b, c, d, correct, explanation="No explanation"):
        """Yangi professional test qo'shish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""INSERT INTO quizzes 
                    (category, question, option_a, option_b, option_c, option_d, correct_option, explanation) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", 
                    (category, question, a, b, c, d, correct, explanation))
                conn.commit()
                return True
        except: return False

    def get_quizzes(self, category=None):
        """Barcha testlarni yoki ma'lum s'ohadagi testlarni olish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                if category:
                    cursor.execute("SELECT * FROM quizzes WHERE category = ?", (category,))
                else:
                    cursor.execute("SELECT * FROM quizzes")
                return [dict(row) for row in cursor.fetchall()]
        except: return []

    def get_random_quizzes(self, limit=5, category=None):
        """Tasodifiy testlarni olish (Foydalanuvchilar uchun)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                if category:
                    cursor.execute("SELECT * FROM quizzes WHERE category = ? ORDER BY RANDOM() LIMIT ?", (category, limit))
                else:
                    cursor.execute("SELECT * FROM quizzes ORDER BY RANDOM() LIMIT ?", (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except: return []

    def delete_quiz(self, quiz_id):
        """Testni o'chirish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM quizzes WHERE id = ?", (quiz_id,))
                conn.commit()
                return cursor.rowcount > 0
        except: return False

    def is_admin(self, user_id):
        """Foydalanuvchi admin ekanligini tekshirish."""
        from config import ADMIN_ID
        if str(user_id) == str(ADMIN_ID): return True
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT is_admin FROM users WHERE user_id = ?", (user_id,))
                res = cursor.fetchone()
                return bool(res[0]) if res else False
        except: return False

    def set_admin(self, user_id, status=True):
        """Admin maqomini berish yoki olib tashlash."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET is_admin = ? WHERE user_id = ?", (1 if status else 0, user_id))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Admin status o'zgartirishda xato: {e}")
            return False

    def add_term(self, term_lat, term_uz, definition, etymology, clinical, pronunciation, category="General"):
        """Yangi terminni lotin va o'zbek tillarida qo'shish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO medical_terms 
                    (term_latin, term_uzbek, definition, etymology, clinical_significance, pronunciation, category)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (term_lat.lower(), term_uz.lower(), definition, etymology, clinical, pronunciation, category))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Termin qo'shishda xato: {e}")
            return False

    def _normalize_text(self, text):
        """Diacritics va accentlarni olib tashlash (Masalan: ā -> a)."""
        import unicodedata
        if not text: return ""
        normalized = unicodedata.normalize('NFD', text.lower())
        return "".join(c for c in normalized if unicodedata.category(c) != 'Mn')

    def search_term_db(self, query):
        """Terminni bazadan aqlli (Lotin yoki O'zbek) qidirish (Exact or Like)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                q = self._normalize_text(query)
                
                # Fetch all terms to find normalized match (or use a better SQL approach if DB is huge)
                # For ~2k terms, fetching and matching in Python is fast.
                cursor.execute("SELECT * FROM medical_terms")
                rows = cursor.fetchall()
                
                for row in rows:
                    if self._normalize_text(row['term_latin']) == q or self._normalize_text(row['term_uzbek']) == q:
                        return dict(row)
                
                # If no exact match after normalization, try LIKE on original
                cursor.execute("""
                    SELECT * FROM medical_terms 
                    WHERE term_latin LIKE ? OR term_uzbek LIKE ?
                """, (f"%{query.lower()}%", f"%{query.lower()}%"))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Search error: {e}")
            return None

    def increment_search(self, user_id):
        """Qidiruv limitini oshirish."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET search_count = search_count + 1 WHERE user_id = ?", (user_id,))
                conn.commit()
        except Exception as e:
            logger.error(f"Search count update error: {e}")

db = DatabaseManager()
