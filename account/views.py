from django.contrib.auth.backends import UserModel
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger, Page
from .models import Profile, Follow
from .forms import *
from django.urls import reverse
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.utils.html import strip_tags, escape, conditional_escape, format_html
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import PasswordResetForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseRedirect
from django.template.loader import render_to_string, get_template
from django.http.response import JsonResponse, Http404
from account.models import MyUser as User
from post.models import Post
from .templatetags.custom_tag import conv
from django.db.models import Q, Count
import os
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import EmailMessage, EmailMultiAlternatives, BadHeaderError
from django.http import HttpResponse, HttpResponseRedirect
from django.template.loader import render_to_string, get_template
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from .tokens import account_activation_token


def password_reset_request(request):
    if request.method == "POST":
        password_reset_form = PasswordResetForm(request.POST)
        if password_reset_form.is_valid():
            data = password_reset_form.cleaned_data['email']
            associated_users = User.objects.filter(Q(email=data))
            if associated_users.exists():
                for user in associated_users:
                    mail_subject = "Requested For Password Reset "
                    current_site = get_current_site(request)
                    message = render_to_string('account/password_reset_email.html', {
                        'user': user,
                        'domain': current_site.domain,
                        'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                        'token': default_token_generator.make_token(user),
                        "email": user.email,
                        'site_name': current_site.name,
                        'protocol': 'https',
                    })
                    to_email = user
                    email = EmailMultiAlternatives(
                        mail_subject, message, to=[to_email]
                    )
                    email.attach_alternative(message, 'text/html')
                    try:
                        email.send()
                    except BadHeaderError:
                        return HttpResponse('<h4>Invalid header found.</h4>')
                    return redirect("/account/password-reset/done/")
    password_reset_form = PasswordResetForm()
    return render(request=request, template_name="account/password_reset.html", context={"password_reset_form":password_reset_form})


def activate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = UserModel._default_manager.get(pk=uid)
    except(TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        return HttpResponseRedirect('/''account/login')
    else:
        return HttpResponse('<h4>Activation link is invalid!</h4>')


def verification(request):
    return render(request, 'account/regmsg.html')


def about(request):
    return render(request, 'account/about.html')


def contactus(request):
    return render(request, 'account/contact_us.html')


def privacy(request):
    return render(request, 'account/privacy.html')


def terms_condition(request):
    return render(request, 'account/Terms and Condition.html')


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        uname = request.POST.get('username')
        if form.is_valid():
            user = form.save(commit=False)
            user.username = uname.replace(' ', '')
            user.email = request.POST.get('email').lower()
            user.is_active = False
            user.save()

            current_site = get_current_site(request)
            mail_subject = 'Activate your account.'
            message = render_to_string('account/acc_active_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            to_email = form.cleaned_data.get('email')
            email = EmailMultiAlternatives(
                mail_subject, message, to=[to_email]
            )
            email.attach_alternative(message, 'text/html')
            email.send()
            return HttpResponseRedirect('/''account/verification')

    else:
        form = RegisterForm()
    return render(request, 'account/register.html', {'form': form})


def Login(request):
    page = 'login'
    user = ''
    if request.user.is_authenticated:
        return redirect('/')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = request.POST.get('email').lower()
            password = request.POST.get('password')

            try:
                if '@' in email:
                    user = User.objects.get(email=email)
                else:
                    user = User.objects.get(username=email)
            except:
                messages.error(request, 'email')

            if '@' in email:
                user = authenticate(request, email=email, password=password)
            else:
                un = User.objects.get(username=email)
                print('EMAIL = ', un.email)
                user = authenticate(request, password=password, email=un.email)

            if user is not None:
                login(request, user)
                return redirect('/')
            else:
                messages.error(request, 'password')

    else:
        form = LoginForm()

    context = {'page': page, 'form': form}
    return render(request, 'account/login.html', context)


class FollowsListView(LoginRequiredMixin, ListView):
    model = Follow
    template_name = 'account/follow.html'
    context_object_name = 'follows'
    paginate_by = 10

    def visible_user(self):
        return get_object_or_404(User, username=self.kwargs.get('username'))

    def get_queryset(self):
        user = self.visible_user()
        return Follow.objects.filter(following=user).order_by('-id')

    def get_context_data(self, *, object_list=None, **kwargs):
        data = super().get_context_data(**kwargs)
        data['follow'] = 'follows'
        return data


class FollowersListView(LoginRequiredMixin, ListView):
    model = Follow
    template_name = 'account/follow.html'
    context_object_name = 'follows'
    paginate_by = 10

    def visible_user(self):
        return get_object_or_404(User, username=self.kwargs.get('username'))

    def get_queryset(self):
        user = self.visible_user()
        return Follow.objects.filter(followers=user).order_by('-id')

    def get_context_data(self, *, object_list=None, **kwargs):
        data = super().get_context_data(**kwargs)
        data['follow'] = 'followers'
        return data


def profile(request, username):
    user = get_object_or_404(User, username=username)
    post = Post.objects.filter(user=user).order_by('-id')
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=user.profile)
        image = request.FILES.get('profileImage' or None)
        cover_image = request.FILES.get('coverImage' or None)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            pro_form = p_form.save(commit=False)
            if image is not None:
                pro_form.profileImage = image
                pro_form.save()
            if cover_image is not None:
                pro_form.coverImage = cover_image
                pro_form.save()
            username = u_form.cleaned_data.get('username')
            messages.add_message(request, messages.INFO, f'{username} your account has been  successfully updated')
            return redirect(reverse('profile', args=[user.username]))

    else:
        u_form = UserUpdateForm(instance=user)
        p_form = ProfileUpdateForm(instance=user.profile)

    visible_user = user
    logged_user = request.user

    can_follow = False
    if request.user.is_authenticated:
        if Follow.objects.filter(following=logged_user,followers=visible_user).exists():
            can_follow = True

    usr = request.user
    all_users = ''

    if request.user.is_authenticated:
        followers = Follow.objects.all().filter(following=user)
        group_ids = []

        for po in followers:
            group_ids.append(po.followers)

        all_users = Profile.objects.filter(Q(state__icontains=usr.profile.state)|Q(country__icontains=usr.profile.country.name))\
            .exclude(user=usr).exclude(user__in=group_ids)

    page = request.GET.get('page', 1)
    paginator = Paginator(post, 2)
    try:
        users_paginator = paginator.get_page(page)
    except PageNotAnInteger:
        users_paginator = paginator.page(1)
    except EmptyPage:
        users_paginator = paginator.page(paginator.num_pages)


    context = {
        'u_form': u_form,
        'p_form': p_form,
        'profile': user,
        'post': users_paginator,
        'po': post,
        'can_follow': can_follow,
        'suggestion_list': all_users[:4]
    }
    return render(request, 'account/profile.html', context)


@login_required
def user_follow(request, username):
    user = request.user
    user_profile = User.objects.get(username=username)
    can_follow = False
    if request.user.id is not None:
        follows_between = Follow.objects.filter(following=request.user,
                                                followers=user_profile)

        if Follow.objects.filter(following=user, followers=user_profile).exists():
            if follows_between.count() > 0:
                can_follow = False
                follows_between.delete()
        else:
            new_relation = Follow(following=user, followers=user_profile)
            if follows_between.count() == 0:
                can_follow = True
                new_relation.save()
    total_followers = conv(user_profile.profile.followers.count())
    return JsonResponse({'can_follow': can_follow, 'total_followers': total_followers})
