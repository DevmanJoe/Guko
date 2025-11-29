from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.forms import ModelForm
from django import forms
from django.contrib.auth.forms import UserCreationForm
from account.models import MyUser as User
from django.core.exceptions import ValidationError
from . models import Profile
from phonenumber_field.formfields import PhoneNumberField
from phonenumber_field.widgets import PhoneNumberPrefixWidget
from django.template.defaultfilters import filesizeformat


class RegisterForm(UserCreationForm):
    name = forms.CharField(max_length=21, required=True)
    username = forms.CharField(max_length=10, required=True)
    email = forms.EmailField(required=True)

    def __init__(self, *args, **kwargs):
        super(RegisterForm, self).__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.pop("autofocus", None)

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise ValidationError("Email already exists")
        return email

    class Meta:
        model = User
        fields = ['name', 'username', 'email',
                  ]


class LoginForm(forms.Form):
    email = forms.EmailField(label='Email', widget=forms.NumberInput(attrs={"type": "text", 'class': 'form-controls', 'required': True, 'placeholder': 'Email or username',
                                                            'autofocus': False}))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'class': 'form-controls', 'required': True, 'placeholder': 'Password',
                                                            }))


    class Meta:
        model = User
        fields = ['email', 'password']


class ProfileUpdateForm(forms.ModelForm):
    phone_number = PhoneNumberField(widget=PhoneNumberPrefixWidget(initial='+234'))

    class Meta:
        model = Profile
        fields = ['bio', 'website', 'phone_number', 'state', 'gender', 'country']
        widgets = {
            'coverImage': forms.FileInput(),
            'profileImage': forms.FileInput(),
        }#'coverImage', 'profileImage',


class UserUpdateForm(forms.ModelForm):
    # email = forms.EmailField()

    class Meta:
        model = User
        fields = ['name']
