"""Fill an empty site with sample content so it looks complete.

    python manage.py seed_demo          # only fills empty tables
    python manage.py seed_demo --reset  # deletes sample tables first

Everything here is placeholder text: replace it in the admin panel.
Real names, phones and photos must come from the school.
"""
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from school import models as m


def tr(uz, ru, en, field):
    return {f"{field}_uz": uz, f"{field}_ru": ru, f"{field}_en": en}


class Command(BaseCommand):
    help = "Fill the site with sample (placeholder) content"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="delete existing content first")

    def handle(self, *args, reset=False, **kw):
        tables = [m.Page, m.Person, m.Program, m.NewsPost, m.Event, m.Album, m.Document,
                  m.AdmissionStep, m.ImportantDate, m.Requirement, m.FAQ]
        if reset:
            for t in tables:
                t.objects.all().delete()

        self.settings()
        if not m.Page.objects.exists():
            self.pages()
        if not m.Person.objects.exists():
            self.people()
        if not m.Program.objects.exists():
            self.programs()
        if not m.NewsPost.objects.exists():
            self.news()
        if not m.Event.objects.exists():
            self.events()
        if not m.Album.objects.exists():
            for i, (uz, ru, en) in enumerate([
                ("Bilimlar kuni", "День знаний", "Knowledge Day"),
                ("Robototexnika to‘garagi", "Кружок робототехники", "Robotics club"),
                ("Sport musobaqalari", "Спортивные соревнования", "Sports day"),
                ("Olimpiada g‘oliblari", "Победители олимпиад", "Olympiad winners"),
            ]):
                m.Album.objects.create(order=i, date=date(2026, 9, 2) + timedelta(days=20 * i), **tr(uz, ru, en, "title"))
        if not m.AdmissionStep.objects.exists():
            self.admissions()
        self.stdout.write(self.style.SUCCESS("Sample content is ready."))

    def settings(self):
        s = m.SiteSettings.load()
        if s.hero_text_uz:
            return
        data = {
            **tr("Izboskan tumani ixtisoslashtirilgan maktabi", "Специализированная школа Избасканского района",
                 "Izboskan District Specialized School", "school_name"),
            **tr("Izboskan IMA", "Избаскан ИМА", "Izboskan IMA", "short_name"),
            **tr("Aniq fanlar va IT bo‘yicha ixtisoslashtirilgan maktab", "Специализированная школа точных наук и IT",
                 "A specialized school for science and IT", "tagline"),
            **tr("Iqtidorli bolalar uchun zamonaviy ta’lim maskani",
                 "Современная школа для одарённых детей",
                 "A modern school for talented children", "hero_title"),
            **tr("Matematika, informatika va ingliz tili chuqurlashtirib o‘qitiladi. Ta’lim, yotoqxona va ovqatlanish bepul.",
                 "Углублённое изучение математики, информатики и английского языка. Обучение, общежитие и питание бесплатны.",
                 "Advanced mathematics, computer science and English. Tuition, dormitory and meals are free.", "hero_text"),
            **tr("Maktabimiz Ixtisoslashtirilgan ta’lim muassasalari agentligi tizimida faoliyat yuritadi. O‘quvchilar 5-sinfdan boshlab tanlov asosida qabul qilinadi.\n\nBizning maqsadimiz — har bir bolaning iqtidorini ochish va uni xalqaro darajadagi bilimlar bilan ta’minlash.",
                 "Наша школа входит в систему Агентства специализированных образовательных учреждений. Ученики принимаются с 5 класса на конкурсной основе.\n\nНаша цель — раскрыть талант каждого ребёнка и дать ему знания международного уровня.",
                 "Our school is part of the Agency for Specialized Educational Institutions. Pupils are admitted from grade 5 on a competitive basis.\n\nOur goal is to unlock every child’s talent and give them knowledge at an international level.", "about_short"),
            **tr("Andijon viloyati, Izboskan tumani", "Андижанская область, Избасканский район",
                 "Izboskan district, Andijan region", "address"),
            **tr("Dushanba–Shanba, 08:00–17:00", "Понедельник–суббота, 08:00–17:00", "Monday–Saturday, 08:00–17:00", "work_hours"),
            **tr("5-sinf", "5 класс", "Grade 5", "admissions_grade"),
            **tr("5-sinfga qabul tanlov asosida. Arizalar faqat onlayn qabul qilinadi, so‘ng kirish imtihoni o‘tkaziladi.",
                 "Приём в 5 класс — на конкурсной основе. Заявки принимаются только онлайн, затем проходит вступительный экзамен.",
                 "Admission to grade 5 is competitive. Applications are online only, followed by an entrance exam.", "admissions_intro"),
            **tr("Imtihon test shaklida, bir bosqichda o‘tkaziladi: matematika va ingliz tili.\n\nImtihon sanasi, vaqti va joyi SMS orqali yuboriladi va shaxsiy kabinetdagi ruxsatnomada ko‘rsatiladi.\n\nNatijalar imtihondan keyin 20 kun ichida e’lon qilinadi. Rozi bo‘lmasangiz, 3 ish kuni ichida apellyatsiya komissiyasiga murojaat qilishingiz mumkin.",
                 "Экзамен проходит в один этап в форме теста: математика и английский язык.\n\nДата, время и место экзамена приходят по SMS и указаны в пропуске в личном кабинете.\n\nРезультаты объявляются в течение 20 дней после экзамена. При несогласии можно подать апелляцию в течение 3 рабочих дней.",
                 "The exam is a single-stage test in mathematics and English.\n\nThe date, time and place are sent by SMS and shown on the exam pass in your personal cabinet.\n\nResults are announced within 20 days of the exam. If you disagree, you can appeal within 3 working days.", "exam_info"),
            **tr("Kelajakni quradigan yosh avlod", "Молодое поколение, строящее будущее", "A young generation building the future", "footer_text"),
            "stat_students": 420, "stat_teachers": 38, "stat_classes": 18, "stat_awards": 25,
            "phone": "+998 XX XXX XX XX", "email": "info@example.uz",
            "map_lat": "40.896000", "map_lng": "72.247000",
            "telegram": "https://t.me/", "instagram": "https://instagram.com/",
            "admissions_open": False, "admissions_year": "2027/2028",
        }
        for k, v in data.items():
            setattr(s, k, v)
        s.save()

    def pages(self):
        pages = [
            ("about", "missiya", ("Missiya va qadriyatlar", "Миссия и ценности", "Mission & values"),
             ("Bilim, halollik va mehnatsevarlik — maktabimizning asosiy qadriyatlari.\n\nBiz o‘quvchilarni mustaqil fikrlashga, jamoada ishlashga va o‘z bilimini hayotda qo‘llashga o‘rgatamiz.",
              "Знания, честность и трудолюбие — основные ценности нашей школы.\n\nМы учим детей мыслить самостоятельно, работать в команде и применять знания в жизни.",
              "Knowledge, honesty and hard work are our core values.\n\nWe teach pupils to think independently, work in teams and apply what they learn.")),
            ("about", "tarix", ("Maktab tarixi", "История школы", "School history"),
             ("Bu yerga maktab tarixini yozing: qachon ochilgan, qanday yutuqlarga erishgan.",
              "Здесь напишите историю школы: когда открылась, каких успехов добилась.",
              "Write the school’s history here: when it opened and what it has achieved.")),
            ("education", "talim-modeli", ("Ta’lim modeli", "Модель обучения", "Education model"),
             ("Aniq fanlar chuqurlashtirilgan dastur asosida, kichik guruhlarda o‘qitiladi. Darsdan keyin to‘garaklar va olimpiadaga tayyorgarlik mashg‘ulotlari bor.",
              "Точные науки изучаются по углублённой программе в небольших группах. После уроков работают кружки и подготовка к олимпиадам.",
              "Sciences are taught in small groups using an advanced curriculum. After classes there are clubs and olympiad preparation.")),
            ("life", "yotoqxona", ("Yotoqxona", "Общежитие", "Dormitory"),
             ("Uzoq hududlardan kelgan o‘quvchilar uchun zamonaviy yotoqxona mavjud. Yotoqxonada yashovchilar kuniga 4 mahal bepul ovqat bilan ta’minlanadi.",
              "Для учеников из отдалённых районов есть современное общежитие. Проживающие получают бесплатное 4-разовое питание.",
              "Pupils from distant areas can live in our modern dormitory, with 4 free meals a day.")),
            ("life", "togaraklar", ("To‘garaklar", "Кружки", "Clubs"),
             ("Robototexnika, dasturlash, shaxmat, sport va boshqa to‘garaklar.",
              "Робототехника, программирование, шахматы, спорт и другие кружки.",
              "Robotics, programming, chess, sports and more.")),
        ]
        for i, (section, slug, title, body) in enumerate(pages):
            m.Page.objects.create(section=section, slug=slug, order=i, **tr(*title, "title"), **tr(*body, "body"))

    def people(self):
        rows = [
            ("leader", ("Direktor", "Директор", "Principal")),
            ("leader", ("Direktorning o‘quv ishlari bo‘yicha o‘rinbosari", "Заместитель директора по учебной работе", "Deputy principal for academics")),
            ("leader", ("Direktorning ma’naviy-ma’rifiy ishlar bo‘yicha o‘rinbosari", "Заместитель директора по воспитательной работе", "Deputy principal for student affairs")),
            ("teacher", ("Matematika", "Математика", "Mathematics")),
            ("teacher", ("Informatika", "Информатика", "Computer science")),
            ("teacher", ("Ingliz tili", "Английский язык", "English")),
            ("teacher", ("Fizika", "Физика", "Physics")),
        ]
        for i, (kind, label) in enumerate(rows):
            data = tr("Ism Familiya", "Имя Фамилия", "Name Surname", "name")
            if kind == "leader":
                data.update(tr(*label, "role"))
                data.update(tr("Dushanba, 10:00–12:00", "Понедельник, 10:00–12:00", "Monday, 10:00–12:00", "reception"))
            else:
                data.update(tr(*label, "subject"))
                data.update(tr("O‘qituvchi", "Учитель", "Teacher", "role"))
            m.Person.objects.create(kind=kind, order=i, **data)

    def programs(self):
        rows = [
            ("∑", ("Matematika", "Математика", "Mathematics"),
             ("Chuqurlashtirilgan matematika va olimpiadaga tayyorgarlik", "Углублённая математика и подготовка к олимпиадам", "Advanced mathematics and olympiad preparation")),
            ("💻", ("Dasturlash", "Программирование", "Programming"),
             ("Python, algoritmlar va veb-dasturlash asoslari", "Python, алгоритмы и основы веб-разработки", "Python, algorithms and web development basics")),
            ("🤖", ("Robototexnika", "Робототехника", "Robotics"),
             ("Arduino va sensorlar bilan amaliy loyihalar", "Практические проекты с Arduino и датчиками", "Hands-on projects with Arduino and sensors")),
            ("🌍", ("Ingliz tili", "Английский язык", "English"),
             ("IELTS darajasiga tayyorlov", "Подготовка к уровню IELTS", "Preparation for IELTS level")),
            ("⚛️", ("Fizika", "Физика", "Physics"),
             ("Laboratoriya tajribalari bilan", "С лабораторными опытами", "With laboratory experiments")),
            ("🧪", ("Kimyo va biologiya", "Химия и биология", "Chemistry & biology"),
             ("Tabiiy fanlarni amaliy o‘rganish", "Практическое изучение естественных наук", "Practical natural sciences")),
        ]
        for i, (icon, title, summary) in enumerate(rows):
            m.Program.objects.create(icon=icon, order=i, **tr(*title, "title"), **tr(*summary, "summary"),
                                     **tr(*summary, "body"))

    def news(self):
        today = timezone.localdate()
        rows = [
            ("announcement", 0, True,
             ("Birinchi chorak natijalari e’lon qilindi", "Объявлены итоги первой четверти", "First-quarter results announced"),
             ("Natijalar bilan sinf rahbarlari orqali tanishishingiz mumkin.", "С результатами можно ознакомиться у классных руководителей.", "Ask your child’s class teacher for the results.")),
            ("achievement", 5, False,
             ("O‘quvchimiz viloyat olimpiadasida 1-o‘rinni egalladi", "Наш ученик занял 1 место на областной олимпиаде", "Our pupil won 1st place at the regional olympiad"),
             ("Matematika fanidan viloyat bosqichida g‘oliblikni qo‘lga kiritdi.", "Победа в областном этапе олимпиады по математике.", "Winner of the regional stage of the mathematics olympiad.")),
            ("news", 12, False,
             ("Yangi robototexnika laboratoriyasi ochildi", "Открылась новая лаборатория робототехники", "A new robotics lab has opened"),
             ("Laboratoriya zamonaviy jihozlar bilan ta’minlangan.", "Лаборатория оснащена современным оборудованием.", "The lab has modern equipment.")),
            ("news", 20, False,
             ("Ota-onalar yig‘ilishi bo‘lib o‘tdi", "Прошло родительское собрание", "Parent meeting held"),
             ("Yig‘ilishda o‘quv yili rejalari muhokama qilindi.", "На собрании обсудили планы на учебный год.", "Plans for the school year were discussed.")),
        ]
        for cat, days, pinned, title, summary in rows:
            m.NewsPost.objects.create(category=cat, date=today - timedelta(days=days), is_pinned=pinned,
                                      **tr(*title, "title"), **tr(*summary, "summary"), **tr(*summary, "body"))

    def events(self):
        now = timezone.localtime().replace(hour=10, minute=0, second=0, microsecond=0)
        rows = [
            (7, ("Ochiq eshiklar kuni", "День открытых дверей", "Open day"), ("Maktab binosi", "Здание школы", "School building")),
            (21, ("Matematika olimpiadasi (maktab bosqichi)", "Олимпиада по математике (школьный этап)", "Mathematics olympiad (school stage)"),
             ("Faollar zali", "Актовый зал", "Assembly hall")),
            (-14, ("Bilimlar kuni", "День знаний", "Knowledge Day"), ("Maktab hovlisi", "Школьный двор", "School yard")),
        ]
        for days, title, place in rows:
            m.Event.objects.create(starts_at=now + timedelta(days=days), **tr(*title, "title"), **tr(*place, "location"))

    def admissions(self):
        steps = [
            (("Ro‘yxatdan o‘ting", "Зарегистрируйтесь", "Register"),
             ("ariza.piima.uz saytiga kiring va JSHSHIR (14 xonali) orqali shaxsingizni tasdiqlang.",
              "Откройте ariza.piima.uz и подтвердите личность по ПИНФЛ (14 цифр).",
              "Open ariza.piima.uz and confirm your identity with your PINFL (14 digits).")),
            (("Farzandingizni qo‘shing", "Добавьте ребёнка", "Add your child"),
             ("Farzandingizni JSHSHIR yoki tug‘ilganlik guvohnomasi orqali qo‘shing.",
              "Добавьте ребёнка по ПИНФЛ или свидетельству о рождении.",
              "Add your child with their PINFL or birth certificate.")),
            (("Maktabni tanlang", "Выберите школу", "Choose the school"),
             ("Ro‘yxatdan Izboskan tumani ixtisoslashtirilgan maktabini tanlang.",
              "Выберите в списке специализированную школу Избасканского района.",
              "Choose the Izboskan district specialized school from the list.")),
            (("Arizani yuboring", "Отправьте заявку", "Submit"),
             ("Hujjatlarni yuklang, tekshiring va yuboring. Holatini shaxsiy kabinetda kuzatasiz.",
              "Загрузите документы, проверьте и отправьте. Статус виден в личном кабинете.",
              "Upload the documents, check and submit. Track the status in your personal cabinet.")),
        ]
        for i, (title, text) in enumerate(steps):
            m.AdmissionStep.objects.create(order=i, **tr(*title, "title"), **tr(*text, "text"))

        reqs = [
            ("Ota-ona yoki vasiyning JSHSHIR va telefon raqami", "ПИНФЛ и телефон родителя или опекуна", "Parent or guardian’s PINFL and phone number"),
            ("Bolaning tug‘ilganlik guvohnomasi yoki JSHSHIR", "Свидетельство о рождении или ПИНФЛ ребёнка", "Child’s birth certificate or PINFL"),
            ("Oxirgi 2 oyda tushgan rasm", "Фото, сделанное в последние 2 месяца", "A photo taken within the last 2 months"),
            ("O‘quvchining tabeli", "Табель ученика", "The pupil’s report card"),
        ]
        for i, r in enumerate(reqs):
            m.Requirement.objects.create(order=i, **tr(*r, "text"))

        dates = [
            (date(2027, 5, 15), ("Ro‘yxatdan o‘tish boshlanadi", "Начало регистрации", "Registration opens")),
            (date(2027, 6, 4), ("Ro‘yxatdan o‘tish tugaydi", "Конец регистрации", "Registration closes")),
            (date(2027, 7, 4), ("Kirish imtihoni", "Вступительный экзамен", "Entrance exam")),
            (date(2027, 8, 19), ("Natijalar e’lon qilinadi", "Объявление результатов", "Results announced")),
        ]
        for d, label in dates:
            m.ImportantDate.objects.create(date=d, **tr(*label, "label"))

        faqs = [
            (("O‘qish pullikmi?", "Обучение платное?", "Is tuition paid?"),
             ("Yo‘q. Ta’lim mutlaqo bepul. Kunduzgi o‘quvchilar kuniga 2 mahal, yotoqxonadagilar 4 mahal bepul ovqatlanadi.",
              "Нет. Обучение полностью бесплатное. Приходящие ученики получают 2-разовое, проживающие в общежитии — 4-разовое бесплатное питание.",
              "No. Tuition is completely free. Day pupils get 2 free meals a day, dormitory pupils get 4.")),
            (("Qaysi sinflarga qabul qilinadi?", "В какие классы принимают?", "Which grades do you admit?"),
             ("Asosan 5-sinfga. Yuqori sinflarda bo‘sh o‘rin bo‘lsa, alohida imtihon e’lon qilinadi.",
              "В основном в 5 класс. При наличии мест в старших классах объявляется отдельный экзамен.",
              "Mainly grade 5. If places open in higher grades, a separate exam is announced.")),
            (("Yotoqxona bormi?", "Есть ли общежитие?", "Is there a dormitory?"),
             ("Ha, uzoq hududlardan kelgan o‘quvchilar uchun yotoqxona mavjud.",
              "Да, для учеников из отдалённых районов есть общежитие.",
              "Yes, there is a dormitory for pupils from distant areas.")),
            (("Imtihon qaysi fanlardan?", "По каким предметам экзамен?", "What subjects are in the exam?"),
             ("Matematika va ingliz tili, test shaklida.", "Математика и английский язык, в форме теста.",
              "Mathematics and English, as a test.")),
        ]
        for i, (q, a) in enumerate(faqs):
            m.FAQ.objects.create(order=i, **tr(*q, "question"), **tr(*a, "answer"))
