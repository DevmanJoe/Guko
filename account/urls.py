from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.views.generic.base import TemplateView
from . views import FollowsListView, FollowersListView

from django.urls import path, register_converter
from post.utils import HashIdConverter
from django.contrib.auth import views as auth_views

register_converter(HashIdConverter, "hashid")


app_name = 'account'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.Login, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('userfollow/<str:username>', views.user_follow, name='user-follow'),
    path('<str:username>/follows', FollowsListView.as_view(), name='user-follows'),
    path('<str:username>/followers', FollowersListView.as_view(), name='user-followers'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
    path('verification', views.verification, name='verification'),
    path('password-reset/', views.password_reset_request, name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='account/password_reset_done.html'),
         name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view
    (template_name='account/password_reset_confirm.html'),
         name='password_reset_confirm'),
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain")),
    path('about', views.about, name="about"),
    path('contact-us', views.contactus, name="contact_us"),
    path('privacypolicy', views.privacy, name="privacy"),
    path('termsandcondition', views.terms_condition, name="terms_condition"),
]