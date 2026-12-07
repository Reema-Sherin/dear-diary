# Dear Diary ♡

A private, AI-assisted journaling web app built with Django. Write entries, track your moods, and ask questions about your own diary, with the AI running **locally on your computer**, so your entries never leave your machine.

🎥 [Watch the 2-minute demo](https://youtu.be/c60XsaeQvX4)

🌐 [Try the live demo](https://reemah.pythonanywhere.com) (login: `demo` / `demo-pass-123`; AI features run locally, so watch the video for those)

## 💭 Why I built this

Journaling has always been where I find peace, but once college got busy, I struggled to find the time to sit down and write. I wanted a way to simply speak my thoughts and have them saved, even on the busiest days.

Dear Diary grew from that idea: voice journaling for hectic days, daily prompts and streaks to keep the habit alive, and a private AI that runs on my own laptop so my most personal writing never leaves it.

## ✨ Features

**Journaling**
- Sign up, log in, and keep a private diary (every query is scoped to the logged-in user)
- Write, edit, delete and search entries, with optional photos
- Moods, tags and favourites
- Voice journaling using the browser's speech recognition (editable text before saving)
- Daily writing prompts

**Insights**
- Mood doughnut chart, weekly mood chart and a monthly mood calendar
- Writing streaks and "On this day" memories

**Personal space**
- "My Little Plans": a to-do list with due dates, overdue indicators and a progress bar
- "ME": an achievements timeline with photos

**AI (local, opt-in)**
- **Reflect:** a short, gentle reflection on a single entry
- **Ask Your Diary:** ask questions in plain English. Relevant entries are found with embeddings, and the answer lists the entries it used

## 🔒 Privacy and AI design

- **Opt-in:** AI features are off by default. Every AI view checks the user's consent before doing anything.
- **Local model:** text is processed by [Ollama](https://ollama.com) on your own machine. No API key and no cost.
- **Per-user retrieval:** embeddings are stored per entry, and searches only ever look at the logged-in user's entries.
- **Grounded answers:** Ask Your Diary only sees the top matching entries and shows its sources, so answers can be checked.
- **Safety:** prompts tell the model not to diagnose or give medical advice, and to respond with care and encourage reaching out if an entry suggests distress.
- **Uploads:** photos are limited to 5 MB and verified as real images; files are deleted when their entry is deleted.
- **Voice input:** uses the browser's built-in speech service (Chrome or Edge), which may send audio to the browser vendor. No audio is stored by this app.

## 🛠️ Tech stack

Python, Django, SQLite, HTML/CSS/JavaScript, Chart.js, Ollama (`llama3.2:3b` for text, `nomic-embed-text` for embeddings), NumPy

## 🚀 Run locally

```bash
git clone https://github.com/Reema-Sherin/dear-diary.git
cd dear-diary
python -m venv env
env\Scripts\activate
python -m pip install -r requirements.txt
```

Create your settings file and add a secret key:

```bash
copy .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Paste the key as `DJANGO_SECRET_KEY` in `.env`, then:

```bash
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

### Optional: enable the AI features

1. Install [Ollama](https://ollama.com).
2. Pull the models:
   ```bash
   ollama pull llama3.2:3b
   ollama pull nomic-embed-text
   ```
3. In the app, open **Privacy** and turn on AI features.

Replies take roughly 10 to 40 seconds on a laptop CPU. A 16 GB machine runs the 3B model comfortably.

## ✅ Tests

```bash
python manage.py test
```

Covers access control between users, the AI consent gate, tags, favourites and input validation.

## ⚠️ Limitations

- The AI runs locally, so it can't be used on a hosted demo.
- Embeddings are stored as JSON and compared in Python. That's fine for a personal diary but wouldn't scale to many users (a vector database such as pgvector would be the next step).
- Ask Your Diary searches by meaning, not by date.
- Small local models can make mistakes, so the app shows its sources.

## 📸 Screenshots

### Login
![Dear Diary Login](screenshots/login.jpeg)

### Homepage
![Dear Diary Homepage](screenshots/home.jpeg)

### Write Diary
![Write Diary Page](screenshots/write_entry.jpeg)

### My Memories
![My Memories Page](screenshots/entries.jpeg)

### Entry Details
![Diary Entry Details](screenshots/entry_details.jpeg)

### ME
![ME](screenshots/ME.jpeg)

### To-Do List
![To-Do List](screenshots/to_do.jpeg)

### Mood Calendar
![Mood Calendar](screenshots/mood_calender.jpeg)

### Ask Your Diary
![Ask Your Diary](screenshots/ask_your_diary.jpeg)

### Reflection
![Reflection](screenshots/reflection.jpeg)

### Privacy
![Privacy](screenshots/privacy.jpeg)

## 👩‍💻 Developer

**Reema Sherin**, B.Tech Computer Science and Engineering student
[GitHub](https://github.com/Reema-Sherin)