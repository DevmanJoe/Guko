from django import forms
from django.contrib.auth.forms import UserCreationForm
# from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from . models import *


def only(value):
    if value.isdigit()==False:
        raise ValidationError('Price field should contain only numbers')


class PostForm(forms.ModelForm):
    content = forms.CharField(max_length=1000000000000, required=False, label='', widget=forms.Textarea(attrs={'class': 'dsc mt-3', 'id': 'dsc',
                                                                     'placeholder': 'Write somthing', 'spellcheck': 'true',
                                                                  }))

    class Meta:
        model = Post
        fields = ['content']


class UpdateForm(forms.ModelForm):
    content = forms.CharField(max_length=1000000, required=False, label='', widget=forms.Textarea(attrs={'class': 'dsc', 'id': 'dsc',
                                                                     'placeholder': '', 'spellcheck': 'true'}))

    class Meta:
        model = Post
        fields = ['content']


class CommentForm(forms.ModelForm):
    content = forms.CharField(label='', widget=forms.Textarea(attrs={'class': 'comment-form', 'id': 'comment',
                                                                     'placeholder': 'comment'}))

    class Meta:
        model = Comment
        fields = ['content']


class ReplyForm(forms.ModelForm):
    content = forms.CharField(label='', widget=forms.Textarea(attrs={'class': 'reply-form reply-comm', 'id': 'reply',
                                                                     'placeholder': 'reply',
                                                                  'rows': 1, 'cols': 40}))

    class Meta:
        model = Comment
        fields = ['content']
