"""Fixed interface words (menu, buttons, headings) in three languages: uz, ru, en.

Site content (news, pages, ...) lives in content/*.yaml instead.
Use in templates: {{ t("key") }}
"""

STRINGS = {
    # menu
    "home": ("Bosh sahifa", "Главная", "Home"),
    "about": ("Biz haqimizda", "О нас", "About us"),
    "education": ("Ta’lim", "Обучение", "Education"),
    "life": ("Maktab hayoti", "Школьная жизнь", "School life"),
    "admissions": ("Qabul", "Приём", "Admissions"),
    "news": ("Yangiliklar", "Новости", "News"),
    "contact": ("Aloqa", "Контакты", "Contact"),
    "leadership": ("Rahbariyat", "Руководство", "Leadership"),
    "teachers": ("O‘qituvchilarimiz", "Наши учителя", "Our teachers"),
    "programs": ("Ta’lim yo‘nalishlari", "Направления обучения", "Study programs"),
    "gallery": ("Fotogalereya", "Фотогалерея", "Photo gallery"),
    "events": ("Tadbirlar", "Мероприятия", "Events"),
    "documents": ("Hujjatlar", "Документы", "Documents"),
    "apply": ("Ariza topshirish", "Подать заявку", "Apply now"),
    "menu": ("Menyu", "Меню", "Menu"),
    "language": ("Til", "Язык", "Language"),
    # common
    "more": ("Batafsil", "Подробнее", "Learn more"),
    "all": ("Barchasi", "Все", "All"),
    "back": ("Orqaga", "Назад", "Back"),
    "read_news": ("O‘qish", "Читать", "Read"),
    "download": ("Yuklab olish", "Скачать", "Download"),
    "nothing_yet": ("Hozircha ma’lumot yo‘q.", "Пока нет информации.", "Nothing here yet."),
    "prev": ("Oldingi", "Предыдущая", "Previous"),
    "next": ("Keyingi", "Следующая", "Next"),
    "page_of": ("sahifa", "стр.", "page"),
    "photos": ("rasm", "фото", "photos"),
    "close": ("Yopish", "Закрыть", "Close"),
    "back_to_top": ("Yuqoriga", "Наверх", "Back to top"),
    # home
    "students": ("o‘quvchi", "учеников", "students"),
    "teachers_n": ("o‘qituvchi", "учителей", "teachers"),
    "classes": ("sinf", "классов", "classes"),
    "awards": ("olimpiada g‘olibi", "призёров олимпиад", "olympiad winners"),
    "latest_news": ("So‘nggi yangiliklar", "Последние новости", "Latest news"),
    "upcoming_events": ("Yaqin tadbirlar", "Ближайшие мероприятия", "Upcoming events"),
    "past_events": ("O‘tgan tadbirlar", "Прошедшие мероприятия", "Past events"),
    "cta_title": ("Farzandingiz shu yerda o‘qishini xohlaysizmi?", "Хотите, чтобы ваш ребёнок учился у нас?",
                  "Would you like your child to study here?"),
    "cta_text": ("Qabul tartibi, hujjatlar va imtihon haqida to‘liq ma’lumot.",
                 "Порядок приёма, документы и экзамен — всё на одной странице.",
                 "Everything about the admission process, documents and the exam."),
    "admissions_info": ("Qabul haqida", "О приёме", "Admissions info"),
    # admissions
    "adm_open": ("Qabul ochiq", "Приём открыт", "Admissions open"),
    "adm_closed": ("Hozircha yopiq", "Пока закрыт", "Closed for now"),
    "adm_for_year": ("o‘quv yili uchun qabul", "учебный год: приём", "academic year admissions"),
    "adm_only_portal": ("Arizalar faqat rasmiy portal orqali qabul qilinadi",
                        "Заявки принимаются только через официальный портал",
                        "Applications are accepted only through the official portal"),
    "go_portal": ("Portalga o‘tish", "Перейти на портал", "Go to the portal"),
    "free": ("Bepul", "Бесплатно", "Free"),
    "free_text": ("Ariza ham, imtihon ham pulsiz", "Заявка и экзамен бесплатны", "No fee for applying or the exam"),
    "online": ("Onlayn", "Онлайн", "Online"),
    "online_text": ("Maktabga kelish shart emas", "Приходить в школу не нужно", "No need to visit the school"),
    "grade": ("Sinf", "Класс", "Grade"),
    "exam": ("Imtihon", "Экзамен", "Exam"),
    "how_to_apply": ("Qanday ariza topshiriladi", "Как подать заявку", "How to apply"),
    "what_you_need": ("Nima kerak", "Что нужно", "What you need"),
    "important_dates": ("Muhim sanalar", "Важные даты", "Important dates"),
    "dates_note": ("Sanalarni agentlik belgilaydi va o‘zgarishi mumkin. Aniq ma’lumot portalda.",
                   "Даты устанавливает агентство, они могут измениться. Точная информация — на портале.",
                   "Dates are set by the agency and may change. The portal has the latest information."),
    "safety_title": ("Ehtiyot bo‘ling", "Будьте осторожны", "Stay safe"),
    "safety_text": ("Ariza va imtihon mutlaqo bepul. Hech kimga pul to‘lamang va hujjatlaringizni vositachilarga bermang.",
                    "Заявка и экзамен полностью бесплатны. Никому не платите и не передавайте документы посредникам.",
                    "Applying and the exam are completely free. Do not pay anyone and do not give your documents to middlemen."),
    "call_center": ("Agentlik call-markazi", "Колл-центр агентства", "Agency call centre"),
    "faq": ("Ko‘p beriladigan savollar", "Частые вопросы", "Frequently asked questions"),
    "entrance_exam": ("Kirish imtihoni", "Вступительный экзамен", "Entrance exam"),
    "questions_contact": ("Savollaringiz bormi? Biz bilan bog‘laning.", "Остались вопросы? Свяжитесь с нами.",
                          "Questions? Get in touch with us."),
    # contact
    "contact_us": ("Biz bilan bog‘laning", "Свяжитесь с нами", "Get in touch"),
    "address": ("Manzil", "Адрес", "Address"),
    "phone": ("Telefon", "Телефон", "Phone"),
    "email": ("Email", "Email", "Email"),
    "work_hours": ("Ish vaqti", "Время работы", "Working hours"),
    "directions": ("Yo‘nalishni ko‘rish", "Проложить маршрут", "Get directions"),
    "write_us": ("Bizga yozing", "Напишите нам", "Write to us"),
    "write_us_text": ("Savolingizni Telegram orqali yuboring yoki qo‘ng‘iroq qiling.",
                      "Напишите вопрос в Telegram или позвоните нам.",
                      "Send your question on Telegram or give us a call."),
    "write_telegram": ("Telegramda yozish", "Написать в Telegram", "Message on Telegram"),
    "call": ("Qo‘ng‘iroq qilish", "Позвонить", "Call us"),
    "your_name": ("Ismingiz", "Ваше имя", "Your name"),
    "your_phone": ("Telefon raqamingiz", "Ваш телефон", "Your phone number"),
    "your_message": ("Xabaringiz", "Ваше сообщение", "Your message"),
    "send": ("Yuborish", "Отправить", "Send"),
    "sent_ok": ("Rahmat! Xabaringiz qabul qilindi, tez orada bog‘lanamiz.",
                "Спасибо! Сообщение получено, мы скоро свяжемся с вами.",
                "Thank you! We received your message and will contact you soon."),
    "form_error": ("Iltimos, maydonlarni to‘g‘ri to‘ldiring.", "Пожалуйста, заполните поля правильно.",
                   "Please fill in the fields correctly."),
    "follow_us": ("Bizni kuzating", "Мы в соцсетях", "Follow us"),
    "reception": ("Qabul kunlari", "Приёмные дни", "Reception hours"),
    "not_found": ("Sahifa topilmadi", "Страница не найдена", "Page not found"),
    "not_found_text": ("Bu sahifa yo‘q yoki ko‘chirilgan.", "Такой страницы нет или она перемещена.",
                       "This page does not exist or has moved."),
    "rights": ("Barcha huquqlar himoyalangan.", "Все права защищены.", "All rights reserved."),
    "cat_news": ("Yangilik", "Новость", "News"),
    "cat_achievement": ("Yutuq", "Достижение", "Achievement"),
    "cat_announcement": ("E’lon", "Объявление", "Announcement"),
}

LANGS = ["uz", "ru", "en"]
LANG_NAMES = {"uz": "O‘zbekcha", "ru": "Русский", "en": "English"}
LANG_INDEX = {"uz": 0, "ru": 1, "en": 2}


def t(key, lang="uz"):
    row = STRINGS.get(key)
    if row is None:
        raise KeyError(f"No interface text for {key!r} in ui.py")
    return row[LANG_INDEX.get(lang, 0)]
