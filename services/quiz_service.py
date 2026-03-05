# Tibbiy testlar bazasi

QUIZ_DATA = {
    "anatomiya": [
        {
            "question": "Inson tanasidagi eng uzun suyak qaysi?",
            "options": ["Femur (Son suyagi)", "Humerus (Yelka suyagi)", "Tibia (Katta boldir)", "Radius"],
            "correct_index": 0,
            "explanation": "Femur – inson tanasidagi eng uzun va eng kuchli suyak hisoblanadi."
        },
        {
            "question": "Yurakning qaysi kamerasi qonni aortaga haydaydi?",
            "options": ["O'ng bo'lmacha", "O'ng qorincha", "Chap bo'lmacha", "Chap qorincha"],
            "correct_index": 3,
            "explanation": "Chap qorincha qisqarganda kislorodga boy qonni aorta orqali butun tana bo'ylab yuboradi."
        },
        {
            "question": "Eng katta ichki a'zo qaysi?",
            "options": ["Buyrak", "Jigar", "Yurak", "O'pka"],
            "correct_index": 1,
            "explanation": "Jigar inson tanasidagi eng katta ichki a'zo bo'lib, juda ko'p metabolik vazifalarni bajaradi."
        }
    ],
    "farmakologiya": [
        {
            "question": "Qaysi guruh preparatlari bakteriyalarning hujayra devori sintezini ingibitsiya qiladi?",
            "options": ["Aminoglikozidlar", "Penitsillinlar", "Tetratsiklinlar", "Makrolidlar"],
            "correct_index": 1,
            "explanation": "Penitsillinlar va boshqa beta-laktam antibiotiklar bakteriya devori sintezini to'xtatadi."
        },
        {
            "question": "Analgetik-antipiretik xususiyatga ega preparatni belgilang:",
            "options": ["Amoksitsillin", "Paratsetamol", "Geparin", "Diazepam"],
            "correct_index": 1,
            "explanation": "Paratsetamol ham og'riq qoldiruvchi (analgetik), ham isitma tushiruvchi (antipiretik) ta'sirga ega."
        }
    ],
    "ichki_kasalliklar": [
        {
            "question": "Qandli diabetning 1-turi nimaga bog'liq?",
            "options": ["Semizikka", "Insulin yetishmovchiligiga", "Yurak yetishmovchiligiga", "Buyrak kasalligiga"],
            "correct_index": 1,
            "explanation": "1-tur qandli diabet autoimmun kasallik bo'lib, unda insulin ishlab chiqaruvchi hujayralar nobud bo'ladi."
        }
    ]
}

class QuizService:
    @staticmethod
    def get_categories():
        return list(QUIZ_DATA.keys())

    @staticmethod
    def get_questions(category):
        return QUIZ_DATA.get(category, [])

quiz_service = QuizService()
