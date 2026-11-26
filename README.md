# Izboskan IMA: school website

Website for a specialized (piima) school, with an admin panel where staff
edit everything themselves. Languages: Uzbek (Latin, default), Russian, English.

## What's on the site
- **Home:** hero with "Apply" button, numbers (students, teachers…), about, programs, latest news, upcoming events, gallery, call to action
- **Admissions (Qabul):** open/closed status, link to ariza.piima.uz, key facts, 4 steps, what you need, safety warning + call centre 1206, exam info, important dates, FAQ
- **News** with categories (news / achievement / announcement) and pages; a pinned post shows as a yellow bar at the top of every page
- **Events** (upcoming and past), **Study programs**, **Leadership**, **Teachers**, **Photo gallery** (albums with a full-screen viewer), **Documents** (downloads)
- **Free pages** for About / Education / School life menus (mission, history, dormitory, clubs…), added from the admin
- **Contact:** address, phones, email, hours, social links, map, "get directions", and a message form (messages land in the admin)
- Works on phones; sitemap.xml and robots.txt for Google

## Admin panel
`/admin/` → log in → everything is under **Maktab sayti**. Each text has **UZ / RU / EN**
tabs; only Uzbek is required (empty translations show the Uzbek text). Big photos are
shrunk automatically. Start with **Sayt sozlamalari** (school name, phone, map, admissions on/off).

## Run locally
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo        # sample content (placeholders)
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver        # http://127.0.0.1:8000/uz/
.venv/bin/python manage.py test school
```

## Put it online (Ubuntu 24.04 server)
1. Copy the code: `bash deploy/deploy.sh <server-ip>` (first time: it fails at update; that's fine)
2. On the server as root: `bash /opt/school/app/deploy/setup-server.sh <domain>`
3. Create the admin login (the command is printed at the end)
4. Later updates: `bash deploy/deploy.sh <server-ip>`

Data (database + photos) lives in `/opt/school/data`, backed up daily to `/opt/school/backups` (kept 60 days).
