from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.utils import timezone
from .validators import validate_image

class Tag(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=30)

    class Meta:
        unique_together = ('user', 'name')

    def __str__(self):
        return self.name
    
class DiaryEntry(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    MOOD_CHOICES = [
    ('happy', 'Happy 😊'),
    ('calm', 'Calm 😌'),
    ('sad', 'Sad 🥺'),
    ('anxious', 'Anxious 😰'),
    ('grateful', 'Grateful 🤍'),
    ('tired', 'Tired 😴'),
    ('angry', 'Angry 😡'),
    ('excited', 'Excited 🤩'),
    ('lonely', 'Lonely 😔'),
    ('nostalgic', 'Nostalgic 🥹'),
    ('confused', 'Confused 😕'),
    ('bored', 'Bored 😐'),
    ('motivated', 'Motivated 💪'),
    ('relaxed', 'Relaxed 😎'),
    ('hopeful', 'Hopeful 🌈'),
    ('disappointed', 'Disappointed 😞'),
    ('overwhelmed', 'Overwhelmed 😵‍💫'),
    ('inspired', 'Inspired ✨'),
    ('jealous', 'Jealous 😒'),
    ('content', 'Content 🙂'),]
    mood = models.CharField(max_length=20, choices=MOOD_CHOICES, blank=True, default='')
    def __str__(self):
        return self.title
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='diary_entries',
        null=True,
        blank=True
    )
    image = models.ImageField(
    upload_to='diary_images/',
    blank=True,
    null=True,
    validators=[validate_image]
    )
    is_favourite = models.BooleanField(default=False)
    tags = models.ManyToManyField(Tag, blank=True, related_name='entries')

class Achievement(models.Model):
    user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE
)

    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    achieved_on = models.DateField()
    photo = models.ImageField(
        upload_to="achievements/",
        blank=True,
        null=True,
        validators=[validate_image]
    )

class Todo(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)

    due_date = models.DateField(
        null=True,
        blank=True
    )

    due_time = models.TimeField(
        null=True,
        blank=True
    )

    is_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_overdue(self):
        return (
            not self.is_completed
            and self.due_date is not None
            and self.due_date < timezone.localdate()
        )
    def __str__(self):
        return self.title

from django.db.models.signals import post_delete
from django.dispatch import receiver


@receiver(post_delete, sender=DiaryEntry)
def delete_entry_image(sender, instance, **kwargs):
    if instance.image:
        instance.image.delete(save=False)


@receiver(post_delete, sender=Achievement)
def delete_achievement_photo(sender, instance, **kwargs):
    if instance.photo:
        instance.photo.delete(save=False)

class UserSettings(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='journal_settings'
    )
    ai_consent = models.BooleanField(default=False)
    ai_consent_updated = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Settings for {self.user}"

class EntryEmbedding(models.Model):
    entry = models.OneToOneField(
        DiaryEntry, on_delete=models.CASCADE, related_name='embedding'
    )
    vector = models.JSONField()
    updated_at = models.DateTimeField(auto_now=True)