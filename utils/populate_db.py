from database.db_manager import db

def populate_initial_data():
    terms = [
        ("tachycardia", "Tachicardia (Taxikardiya)", "Yurak urishi tezligining normal darajadan (dam olish holatida 100/daq) oshishi.", "Yunoncha 'tachys' (tez) va 'kardia' (yurak).", "Fiziologik (jismoniy mashqlar, hayajon) yoki patologik (isitma, anemiya, gipertireoz) bo'lishi mumkin.", "/ˌtækiˈkɑːrdiə/", "Cardiology"),
        ("leukemia", "Leukemia (Leykemiya)", "Qon hosil qiluvchi a'zolar (asosan suyak ko'migi) saratoni, oq qon hujayralarining nazoratsiz ko'payishi bilan xarakterlanadi.", "Yunoncha 'leukos' (oq) va 'haima' (qon).", "Turli xil formalari mavjud (ALL, AML, CLL, CML) va davolash usullari bunga bog'liq.", "/luːˈkiːmiə/", "Hematology"),
        ("anemia", "Anemia (Anemiya)", "Qonda gemoglobin miqdori yoki eritrotsitlar sonining kamayishi, natijada to'qimalarga yetarli miqdorda kislorod yetib bormaydi.", "Yunoncha 'an-' (yo'qlik) va 'haima' (qon).", "Eng keng tarqalgan turlari: Temir tanqisligi anemiyasi, vitamin B12 tanqisligi, gemolitik anemiya.", "/əˈniːmiə/", "Hematology"),
        ("insulin", "Insulin", "Oshqozon osti bezining 'Langergans orolchalari'dagi beta-hujayralar tomonidan ishlab chiqariladigan gormon.", "Lotincha 'insula' (orolcha).", "Qonda glyukoza miqdorini tartibga soladi. Insulin yetishmovchiligi Qandli Diabet (I tur) kasalligiga sabab bo'ladi.", "/ˈɪnsjʊlɪn/", "Endocrinology"),
        ("auscultation", "Auscultation (Auskultatsiya)", "Inson tanasidagi a'zolar (yurak, o'pka, ichak) faoliyatini eshitish (asosan stetoskop yordamida) usuli.", "Lotincha 'auscultare' (tinglamoq).", "Fizikal tekshiruvning muhim qismi. Masalan: yurak shovqinlari yoki o'pkadagi xirrillashlarni aniqlashda juda qo'l keladi.", "/ˌɔːskəlˈteɪʃn/", "Diagnostics"),
        ("hypertension", "Hypertension (Gipertenziya)", "Arterial qon bosimining turg'un ravishda ko'tarilishi (140/90 mm sim. ust. va undan yuqori).", "Grecha 'hyper' (ortiqcha) va lotincha 'tensio' (kuchlanish).", "Yurak qon-tomir kasalliklari, insult va buyrak yetishmovchiligi uchun asosiy xavf omili hisoblanadi.", "/ˌhaɪpərˈtenʃn/", "Cardiology"),
        ("atherosclerosis", "Atherosclerosis (Ateroskleroz)", "Arteriyalar devorida yog'simon moddalar (xolesterin) to'planib, qon aylanishini qiyinlashtiradigan surunkali kasallik.", "Yunoncha 'athere' (bo'tqa) va 'skleros' (qattiq).", "Yurak ishemik kasalligi va miokard infarktining asosiy sababidir.", "/ˌæθərəʊskləˈrəʊsɪs/", "Cardiology"),
        ("hypoxia", "Hypoxia (Gipoksiya)", "To'qimalarning kislorod bilan yetarli darajada ta'minlanmasligi holati.", "Yunoncha 'hypo' (past) va 'oxos' (kislorod).", "Markaziy asab tizimi va yurak faoliyatiga jiddiy zarar yetkazishi mumkin, ayniqsa o'tkir holatlarda.", "/haɪˈpɒksiə/", "Physiology"),
        ("homeostasis", "Homeostasis (Gomeostaz)", "Organizmning ichki muhiti (harorat, pH, suv muvozanati) doimiyligini saqlash xususiyati.", "Yunoncha 'homoios' (o'xshash) va 'stasis' (turg'unlik).", "Gomeostazning buzilishi deyarli barcha kasalliklarning asosi hisoblanadi (masalan, kislota-ishqor muvozanatining buzilishi).", "/ˌhəʊmiəʊˈsteɪsɪs/", "Physiology"),
        ("nephron", "Nephron (Nefron)", "Buyrakning asosiy strukturaviy va funksional birligi.", "Yunoncha 'nephros' (buyrak).", "Siydik hosil bo'lish jarayoni (filtratsiya, reabsorbtsiya) aynan nefronlarda amalga oshadi.", "/ˈnefrɒn/", "Nephrology"),
        ("antibiotics", "Antibiotics (Antibiotiklar)", "Bakteriyalarning o'sishi va ko'payishini to'xtatuvchi yoki ularni yo'q qiluvchi moddalar.", "Yunoncha 'anti' (qarshi) va 'bios' (hayot).", "Yuqumli kasalliklarni davolashda inqilobiy ahamiyatga ega, biroq antibiotiklarga chidamlilik (rezistentlik) hozirgi zamonning eng katta muammosidir.", "/ˌæntibaɪˈɒtɪks/", "Pharmacology"),
        ("metabolism", "Metabolism (Metabolizm)", "Organizmda moddalar va energiyaning almashinuvi jarayonlari (anabolizm va katabolizm).", "Yunoncha 'metabole' (o'zgarish).", "Metabolik kasalliklar (masalan, semizlik, podagra) ushbu jarayonlarning buzilishi natijasidir.", "/məˈtæbəlɪzəm/", "Physiology"),
        ("infarction", "Infarction (Infarkt)", "Qon aylanishining to'satdan to'xtashi natijasida a'zo yoki to'qima qismining nobud bo'lishi (nekroz).", "Lotincha 'infarcire' (to'ldirmoq, tiqilib qolmoq).", "Eng ko'p uchraydigan turi miokard infarkti (yurak mushagi nekrozi) bo'lib, shoshilinch tibbiy yordam talab qiladi.", "/ɪnˈfɑːrkʃn/", "Cardiology"),
        ("hemoglobin", "Hemoglobin (Gemoglobin)", "Eritrotsitlar tarkibidagi, kislorodni tashiydigan murakkab oqsil (temir tutuvchi pigment).", "Yunoncha 'haima' (qon) va lotincha 'globus' (shar).", "Gemoglobin darajasining pasayishi anemiya, ko'payishi esa eritrotsitozdan dalolat berishi mumkin.", "/ˈhiːməˌɡləʊbɪn/", "Hematology")
    ]
    
    for t in terms:
        db.add_term(*t)
    print("Initial medical terms populated!")

if __name__ == "__main__":
    populate_initial_data()
