from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils.html import escape

from .models import DiaryEntry, Tag, UserSettings

from django.test import override_settings

@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class BaseTestCase(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password='Str0ng-pass!')
        self.bob = User.objects.create_user('bob', password='Str0ng-pass!')
        self.entry = DiaryEntry.objects.create(
            title='Secret', content='Private text', user=self.alice, mood='happy'
        )

    def login(self, user):
        self.client.force_login(user)


class AccessControlTests(BaseTestCase):
    def test_home_requires_login(self):
        response = self.client.get(reverse('home'))
        self.assertRedirects(
            response, '/accounts/login/?next=/', fetch_redirect_response=False
        )

    def test_other_user_cannot_view_edit_or_delete_entry(self):
        self.login(self.bob)
        for name in ('entry_detail', 'edit_entry', 'delete_entry'):
            response = self.client.get(reverse(name, args=[self.entry.id]))
            self.assertEqual(response.status_code, 404, name)

    def test_other_user_cannot_favourite_entry(self):
        self.login(self.bob)
        response = self.client.post(reverse('toggle_favourite', args=[self.entry.id]))
        self.assertEqual(response.status_code, 404)
        self.entry.refresh_from_db()
        self.assertFalse(self.entry.is_favourite)


class AIConsentTests(BaseTestCase):
    def test_consent_is_off_by_default(self):
        self.login(self.alice)
        self.client.get(reverse('privacy_settings'))
        self.assertFalse(UserSettings.objects.get(user=self.alice).ai_consent)

    def test_reflect_redirects_to_privacy_without_consent(self):
        self.login(self.alice)
        response = self.client.post(reverse('reflect_on_entry', args=[self.entry.id]))
        self.assertRedirects(response, reverse('privacy_settings'))

    def test_ask_redirects_to_privacy_without_consent(self):
        self.login(self.alice)
        response = self.client.post(reverse('ask_diary'), {'question': 'hello'})
        self.assertRedirects(response, reverse('privacy_settings'))

    @patch('journal.views.find_similar', side_effect=requests.ConnectionError)
    @patch('journal.views.index_missing')
    def test_ask_shows_friendly_error_when_ollama_is_down(self, _index, _find):
        UserSettings.objects.create(user=self.alice, ai_consent=True)
        self.login(self.alice)
        response = self.client.post(reverse('ask_diary'), {'question': 'hello'})
        self.assertContains(response, escape("The AI isn't running right now"))

class EntryTests(BaseTestCase):
    def test_favourite_toggles(self):
        self.login(self.alice)
        url = reverse('toggle_favourite', args=[self.entry.id])
        self.client.post(url)
        self.entry.refresh_from_db()
        self.assertTrue(self.entry.is_favourite)
        self.client.post(url)
        self.entry.refresh_from_db()
        self.assertFalse(self.entry.is_favourite)

    def test_tags_are_saved_lowercase_per_user(self):
        self.login(self.alice)
        self.client.post(reverse('write_entry'), {
            'title': 'Trip', 'content': 'Went out', 'tags': 'Family, College',
        })
        entry = DiaryEntry.objects.get(title='Trip')
        self.assertEqual({t.name for t in entry.tags.all()}, {'family', 'college'})
        self.assertFalse(Tag.objects.filter(user=self.bob).exists())

    def test_invalid_mood_is_stored_as_blank(self):
        self.login(self.alice)
        self.client.post(reverse('write_entry'), {
            'title': 'Odd', 'content': 'Text', 'mood': 'not-a-mood',
        })
        self.assertEqual(DiaryEntry.objects.get(title='Odd').mood, '')

    def test_empty_title_is_rejected(self):
        self.login(self.alice)
        response = self.client.post(reverse('write_entry'), {
            'title': '   ', 'content': 'Text',
        })
        self.assertContains(response, 'Please add a title')
        self.assertEqual(DiaryEntry.objects.filter(user=self.alice).count(), 1)

    def test_entries_page_only_lists_own_entries(self):
        DiaryEntry.objects.create(title='Bobs note', content='x', user=self.bob)
        self.login(self.alice)
        response = self.client.get(reverse('entries'))
        self.assertContains(response, 'Secret')
        self.assertNotContains(response, 'Bobs note')