from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from . models import *
from django.conf import settings
from django.forms import ClearableFileInput


class MsgForm(forms.ModelForm):
    body = forms.CharField(required=False, widget=forms.Textarea(attrs={'type': 'text', 'placeholder': 'Type message...', 'spellcheck': 'true',
                                                        'class': 'type_msg two form-control', 'id':'body', 'rows': 1
                                                        }))

    class Meta:
        model = Message
        fields = ['body']
