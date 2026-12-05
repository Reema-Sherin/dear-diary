from django import forms
from .models import Achievement, Todo

class AchievementForm(forms.ModelForm):

    class Meta:
        model = Achievement
        fields = [
            'title',
            'description',
            'achieved_on',
            'photo'
        ]
        widgets = {
            'achieved_on': forms.DateInput(
                attrs={'type': 'date'}
            )
        }

class TodoForm(forms.ModelForm):

    class Meta:
        model = Todo
        fields = ['title', 'due_date', 'due_time']

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'What would you like to do?'
            }),

            'due_date': forms.DateInput(attrs={
                'type': 'date'
            }),

            'due_time': forms.TimeInput(attrs={
                'type': 'time'
            }),
        }