from datetime import timedelta

import requests
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from journal.ai import index_entry
from journal.models import Achievement, DiaryEntry, Tag, Todo, UserSettings

USERNAME = "demo"
PASSWORD = "demo-pass-123"

# (days_ago, hour, title, content, mood, tags)
ENTRIES = [
    (0, 9, "A slow, happy morning",
     "Woke up early, made tea and sat by the window for a while. No rush today. "
     "I finished my project report and it felt really good to tick that off.",
     "happy", "morning, college"),
    (1, 21, "Call with Amma",
     "Talked to Amma for almost an hour. She told me stories from her college days "
     "and I laughed so much. I miss home, but today felt close to it.",
     "grateful", "family"),
    (2, 18, "Study group at the library",
     "Studied data structures with Fida and Nasrin. We explained trees to each other "
     "until it finally clicked. I'm proud that I asked for help instead of struggling alone.",
     "motivated", "college, friends"),
    (4, 22, "Exam week nerves",
     "Three exams in four days and my mind keeps racing. I made a timetable and that "
     "helped a little, but I still feel overwhelmed. One subject at a time.",
     "overwhelmed", "college, exams"),
    (6, 17, "Rain and chai",
     "It rained all evening. We sat on the veranda with hot chai and pazhampori and "
     "watched the road fill up. Simple things really are the best things.",
     "calm", "family, home"),
    (9, 20, "Disappointed about the hackathon",
     "We didn't get shortlisted. I worked so hard on the demo and it still stings. "
     "But my teammates said the idea was strong, and I want to improve it anyway.",
     "disappointed", "college, hackathon"),
    (12, 19, "Beach trip with friends",
     "Went to Kappad beach with the girls. We collected shells, took too many photos and "
     "ate way too much. I want to remember how happy everyone looked today.",
     "excited", "friends, travel"),
    (15, 23, "Missing home",
     "Hostel was quiet tonight. Everyone went home for the weekend and I stayed back to "
     "finish my assignment. A bit lonely, but I called Amma and felt better.",
     "lonely", "family, college"),
    (18, 16, "Won the coding quiz",
     "I came first in the department coding quiz today. I couldn't stop smiling. "
     "Last year I wouldn't even have signed up. Look how far I've come.",
     "happy", "college, achievement"),
    (21, 20, "Learning to cook biryani",
     "Tried making biryani for the first time. The rice was a bit mushy, but everyone "
     "finished it. Next time I'll cook it on lower heat.",
     "content", "family, cooking"),
    (25, 22, "Thinking about the future",
     "Started wondering about internships and what I want to build. I'd love to work "
     "on something with AI that actually helps people. Feeling hopeful and a bit scared.",
     "hopeful", "career, future"),
    (29, 18, "Old photos",
     "Found old school photos while cleaning my cupboard. I laughed at my hairstyle. "
     "It's strange how much I miss those ordinary days.",
     "nostalgic", "family, memories"),
]


class Command(BaseCommand):
    help = "Create a demo account with sample data for screenshots and demos."

    def add_arguments(self, parser):
        parser.add_argument("--index", action="store_true",
                            help="Create embeddings (needs Ollama running)")
        parser.add_argument("--remove", action="store_true",
                            help="Delete the demo account and all its data")

    def handle(self, *args, **opts):
        if opts["remove"]:
            User.objects.filter(username=USERNAME).delete()
            self.stdout.write(self.style.SUCCESS("Demo account removed."))
            return

        user, _ = User.objects.get_or_create(username=USERNAME)
        user.set_password(PASSWORD)
        user.save()

        # Start fresh so the command can be run repeatedly
        DiaryEntry.objects.filter(user=user).delete()
        Tag.objects.filter(user=user).delete()
        Todo.objects.filter(user=user).delete()
        Achievement.objects.filter(user=user).delete()

        UserSettings.objects.update_or_create(
            user=user,
            defaults={"ai_consent": True, "ai_consent_updated": timezone.now()},
        )

        now = timezone.localtime()
        created_entries = []
        for days_ago, hour, title, content, mood, tags in ENTRIES:
            when = now.replace(hour=hour, minute=15, second=0, microsecond=0)
            when -= timedelta(days=days_ago)
            if when > now:
                when = now - timedelta(minutes=5)

            entry = DiaryEntry.objects.create(
                title=title, content=content, mood=mood, user=user
            )
            # created_at is auto_now_add, so set it with update()
            DiaryEntry.objects.filter(pk=entry.pk).update(created_at=when)
            entry.created_at = when

            names = {t.strip() for t in tags.split(",") if t.strip()}
            entry.tags.set(
                [Tag.objects.get_or_create(user=user, name=n)[0] for n in names]
            )
            created_entries.append(entry)

        # A favourite or two
        for entry in created_entries[1:3]:
            entry.is_favourite = True
            entry.save(update_fields=["is_favourite"])

        today = timezone.localdate()
        Todo.objects.create(user=user, title="Submit project report", due_date=today)
        Todo.objects.create(user=user, title="Revise operating systems notes",
                            due_date=today - timedelta(days=1))
        Todo.objects.create(user=user, title="Call Amma",
                            due_date=today + timedelta(days=2))
        Todo.objects.create(user=user, title="Update resume", is_completed=True)
        Todo.objects.create(user=user, title="Buy a new notebook", is_completed=True)

        Achievement.objects.create(
            user=user, title="Won the department coding quiz",
            description="First place out of 40 participants.",
            achieved_on=today - timedelta(days=18))
        Achievement.objects.create(
            user=user, title="Finished my first Django project",
            description="Built Dear Diary with AI features.",
            achieved_on=today - timedelta(days=5))

        if opts["index"]:
            self.stdout.write("Creating embeddings (this can take a minute)...")
            try:
                for entry in created_entries:
                    index_entry(entry)
            except requests.RequestException:
                self.stdout.write(self.style.WARNING(
                    "Ollama isn't running, so embeddings were skipped. "
                    "Ask Your Diary will index them on first use."))

        self.stdout.write(self.style.SUCCESS(
            f"Demo ready. Log in as '{USERNAME}' with password '{PASSWORD}'."))