from django.shortcuts import render
from django.template.loader import render_to_string
from django.utils.html import strip_tags, escape, conditional_escape, format_html
from .models import *
from django.utils.text import slugify
import os
import re
from account.models import Profile, Follow
from account.models import MyUser
from .forms import *
from django.shortcuts import render, get_object_or_404, redirect, Http404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .utils import get_ip, h_encode
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger, Page
from django.http import HttpResponseRedirect, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from account.templatetags.custom_tag import conv, hashtag_links, user_links, unes_ht
from itertools import chain
import random
from django.db.models import Q, Count, Max


def post_list(request):
    user = request.user
    post = Post.objects.order_by('-id')

    all_users = ''

    if request.user.is_authenticated:

        followers = Follow.objects.all().filter(following=user)
        group_ids = []

        Post.objects.order_by('-id')

        for po in followers:
            group_ids.append(po.followers)

        all_users = Profile.objects.filter(Q(state__icontains=user.profile.state)|Q(country__icontains=user.profile.country.name))\
            .exclude(user=request.user).exclude(user__in=group_ids)

    page = request.GET.get('page', 1)
    paginator = Paginator(post, 5)
    try:
        users_paginator = paginator.get_page(page)
    except PageNotAnInteger:
        users_paginator = paginator.page(1)
    except EmptyPage:
        users_paginator = paginator.page(paginator.num_pages)

    context = {
        'post': users_paginator,
        'suggestion_list': all_users[:4]
    }

    return render(request, 'home/home.html', context)


def suggestions(request):
    user = request.user
    all_users = ''

    if request.user.is_authenticated:
        followers = Follow.objects.all().filter(following=user)
        group_ids = []

        for po in followers:
            group_ids.append(po.followers)

        all_users = Profile.objects.filter(Q(state__icontains=user.profile.state)|Q(country__icontains=user.profile.country.name))\
            .exclude(user=request.user).exclude(user__in=group_ids)

    page = request.GET.get('page', 1)
    paginator = Paginator(all_users, 10)
    try:
        users_paginator = paginator.get_page(page)
    except PageNotAnInteger:
        users_paginator = paginator.page(1)
    except EmptyPage:
        users_paginator = paginator.page(paginator.num_pages)


    context = {
        'suggestion_list': users_paginator
    }

    return render(request, 'home/suggestions.html', context)


@login_required
def following_post(request):
    user = request.user

    followers = Follow.objects.all().filter(following=user)
    group_ids = []

    for po in followers:
        group_ids.append(po.followers)

    post = Post.objects.filter(user__in=group_ids).all().order_by('-date')


    if request.user.is_authenticated:
        all_users = Profile.objects.filter(Q(state__icontains=user.profile.state)|Q(country__icontains=user.profile.country.name))\
            .exclude(user=request.user).exclude(user__in=group_ids)

    page = request.GET.get('page', 1)
    paginator = Paginator(post, 2)
    try:
        users_paginator = paginator.get_page(page)
    except PageNotAnInteger:
        users_paginator = paginator.page(1)
    except EmptyPage:
        users_paginator = paginator.page(paginator.num_pages)

    context = {
        'post': users_paginator,
        'suggestion_list': all_users[:4]
    }

    return render(request, 'home/following_post.html', context)


@login_required
def PostDeleteView(request, pk):
    dele = Post.objects.get(pk=pk)

    for dd in dele.file.all():
        os.remove(f'media/{dd.file}')
        dd.delete()

    dele.delete()
    return JsonResponse({'deleted': 'good'}, safe=False)


@login_required
def PostUpdateView(request, pk):
    regex = "#(\w+)"

    post = Post.objects.get(pk=pk)
    if post.user != request.user:
        raise Http404()
    if request.method == 'POST':
        form = UpdateForm(request.POST or None, request.FILES, instance=post)

        if form.is_valid():
            content = escape(form.cleaned_data.get('content'))
            files = request.FILES.getlist('file')

            if len(files) > 6:
                form = PostForm()
                messages.add_message(request, messages.ERROR, "you can't upload more than 5 files")

            p = form.save(commit=False)
            p.user = request.user
            p.date = datetime.datetime.now()
            p.content = escape(form.cleaned_data.get('content'))
            text = escape(form.cleaned_data.get('content'))
            hashtag_list = re.findall(regex, text)
            p.save()
            if len(files) > 0:
                for dd in post.file.all():
                    os.remove(f'media/{dd.file}')
                    dd.delete()

            for f in files:
                img = Mage(file=f)
                img.save()
                p.file.add(img)

            for hashtag in hashtag_list:
                print(hashtag)
                t = Tag(title=hashtag)
                if not Tag.objects.filter(title=hashtag).exists():
                    t.save()
                p.tags.add(Tag.objects.get(title=hashtag))

            return JsonResponse({'msg': 'good', 'pk': post.pk}, safe=False)

    else:
        form = UpdateForm(instance=post)
    context = {
        'form': form,
        'post': post,
        'pk': post.pk,
        'mag': Post.objects.filter(pk=pk).values('file__file'),
    }
    return render(request, 'home/post_update_form.html', context)


def Tags(request, title):
    tag = get_object_or_404(Tag, title=title)
    posts = Post.objects.filter(tags=tag).order_by('-id')

    context = {
        'posts': posts,
        'tag': tag,
    }
    return render(request, 'home/tag.html', context)


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user = request.user

    comment = Comment.objects.filter(post=post, reply=None).order_by('-id')

    ip = get_ip(request)
    if user.is_authenticated:
        if ViewCount.objects.filter(ip=user.username).exists():
            post.views.add(ViewCount.objects.get(ip=user.username))

        else:
            ViewCount.objects.create(ip=user.username)
            post.views.add(ViewCount.objects.get(ip=user.username))
    else:
        if ViewCount.objects.filter(ip=ip).exists():
            post.views.add(ViewCount.objects.get(ip=ip))

        else:
            ViewCount.objects.create(ip=ip)
            post.views.add(ViewCount.objects.get(ip=ip))
    if request.method == 'POST':
        comment_form = CommentForm(request.POST, request.FILES)
        reply_form = ReplyForm(request.POST, request.FILES)

        comment_update_form = CommentForm(request.POST)
        reply_form = ReplyForm(request.POST)
        if comment_form.is_valid() and reply_form.is_valid():
            content = f"{request.POST.get('content')}"
            # content = escape(request.POST.get('content'))
            reply_pk = request.POST.get('comment_pk')
            comment_qs = None

            if reply_pk:
                comment_qs = Comment.objects.get(pk=reply_pk)

            comment = Comment.objects.create(post=post, user=request.user, content=f"{content}", reply=comment_qs)
            comment.save()

            if comment.reply:
                post = post
                comment = comment
                sender = user
                notify = Notification(post=post, text_preview=comment.content, reply=comment.reply, sender=sender,
                                      user=comment.reply.user, notification_type=5)

                if notify.user == user:
                    print(f'NOTIFY ')
                else:
                    notify.save()

            elif comment:
                post = post
                sender = user
                notify = Notification(post=post, sender=sender, user=post.user, notification_type=2)

                if notify.user == user:
                    print(f'NOTIFY ')
                else:
                    notify.save()

        return JsonResponse({'msg': 'good'})

    else:
        comment_form = CommentForm()
        reply_form = ReplyForm()

    is_liked = False
    if post.likes.filter(id=request.user.id).exists():
        is_liked = True
    is_favourite = False
    if post.favourite.filter(id=request.user.id).exists():
        is_favourite = True

    context = {
        'is_liked': is_liked,
        'total_likes': post.total_likes(),
        'total_views': post.total_views(),
        'is_favourite': is_favourite,
        'total_favourite': post.total_favourite(),
        'post': post,
        'comment': comment,
        'comment_form': comment_form,
        'reply_form': reply_form,
    }

    return render(request, 'home/post_detail.html', context)


@login_required
def FavouritePostList(request):
    user = request.user
    post = user.favourite.all()

    page = request.GET.get('page', 1)
    paginator = Paginator(post, 1)
    try:
        users_paginator = paginator.get_page(page)
    except PageNotAnInteger:
        users_paginator = paginator.page(1)
    except EmptyPage:
        users_paginator = paginator.page(paginator.num_pages)

    context = {
        'post': users_paginator,
    }

    return render(request, 'home/favourite.html', context)


@login_required
def DeleteComment(request):
    if request.method == 'POST':
        id = request.POST.get('id')
        comment = Comment.objects.filter(id=id)
        comment.delete()

        return JsonResponse({'deleted': 'good'}, safe=False)


@login_required
def favourite_post(request):
    user = request.user
    post = get_object_or_404(Post, id=request.POST.get("po_id"))
    po_id = request.POST.get("po_id")
    favourite = Favourite.objects.filter(user=user, id=request.POST.get("po_id"))
    is_favourite = False
    if post.favourite.filter(id=user.id).exists():
        post.favourite.remove(user)
        is_favourite = False
        Favourite.objects.filter(user=user, post=post).delete()

    else:
        post.favourite.add(user)
        is_favourite = True
        Favourite.objects.create(user=user, post=post)
    total_favourite = conv(post.total_favourite())
    return JsonResponse({'is_favourite': is_favourite, 'total_favourite': total_favourite, 'po_id': po_id})


@login_required
def like_post(request):
    user = request.user
    post = get_object_or_404(Post, id=request.POST.get("post_id"))
    post_id = request.POST.get("post_id")
    like = Likes.objects.filter(user=user, id=request.POST.get("post_id"))
    is_liked = False
    if post.likes.filter(id=user.id).exists():
        post.likes.remove(user)
        is_liked = False
        Likes.objects.filter(user=user, post=post).delete()

    else:
        post.likes.add(user)
        is_liked = True
        Likes.objects.create(user=user, post=post)
    total_likes = conv(post.total_likes())
    return JsonResponse({'is_liked': is_liked, 'total_likes': total_likes, 'post_id': post_id})


@login_required
def like_comment(request):
    user = request.user
    post = get_object_or_404(Comment, id=request.POST.get("post_id"))
    post_id = request.POST.get("post_id")
    like = CommentLike.objects.filter(user=user, id=request.POST.get("post_id"))
    is_like = False
    if post.comment_likes.filter(id=user.id).exists():
        post.comment_likes.remove(user)
        is_like = False
        CommentLike.objects.filter(user=user, comment=post).delete()

    else:
        post.comment_likes.add(user)
        is_like = True
        CommentLike.objects.create(user=user, comment=post)
    total_comment_likes = conv(post.total_comment_likes())
    return JsonResponse({'is_like': is_like, 'total_comment_likes': total_comment_likes, 'post_id': post_id})


@login_required
@csrf_exempt
def CommentUpdateView(request, pk):

    post = Comment.objects.get(pk=pk)
    if post.user != request.user:
        raise Http404()
    if request.method == 'POST':
        comment_form = CommentForm(request.POST, request.FILES, instance=post)
        reply_form = ReplyForm(request.POST, request.FILES, instance=post)
        if comment_form.is_valid() and reply_form.is_valid():
            content = f"{request.POST.get('content')}"
            reply_pk = request.POST.get('comment_pk')
            comment_qs = None

            if reply_pk:
                r = reply_form.save(commit=False)
                r.content = content
                r.save()

            c = comment_form.save(commit=False)
            c.content = content
            c.save()

            return JsonResponse({'msg': 'good'}, safe=False)

    else:
        comment_form = CommentForm(instance=post)
        reply_form = ReplyForm(instance=post)
    context = {
        'reply_form': reply_form,
        'comment_form': comment_form,
        'id': post.pk,
    }
    t=render_to_string('home/comment_update_form.html', context)
    return JsonResponse({'data':t})
    # return render(request, 'home/comment_update_form.html', context)


@login_required()
def post_form(request):
    regex = "#(\w+)"

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        files = request.FILES.getlist('file')

        if len(files) > 6:
            form = PostForm()
            messages.add_message(request, messages.ERROR, "you can't upload more than 5 files")

        else:
            if form.is_valid():
                if len(files) > 0:
                    p = form.save(commit=False)
                    p.user = request.user
                    p.content = escape(form.cleaned_data.get('content'))
                    text = escape(form.cleaned_data.get('content'))
                    hashtag_list = re.findall(regex, text)

                    p.save()

                    for f in files:
                        img = Mage(file=f)
                        img.save()
                        p.file.add(img)

                    for hashtag in hashtag_list:
                        t = Tag(title=hashtag)
                        if not Tag.objects.filter(title=hashtag).exists():
                            t.save()
                        p.tags.add(Tag.objects.get(title=hashtag))

                sender = p.user
                followers = Follow.objects.all().filter(followers=sender)
                for follower in followers:
                    notify = Notification(post=p, sender=p.user, user=follower.following, notification_type=4)
                    notify.save()

                post = Post.objects.filter(user=request.user, id=Post.objects.aggregate(max_id=Max('id'))['max_id']).first()
                print(post.id)
                return JsonResponse({'msg': 'good', 'postid': f'{h_encode(post.id)}'}, safe=False)

    else:
        form = PostForm()

    context = {
        'form': form,
    }
    return render(request, 'home/post_form.html', context)


def search(request):
    post = ""
    tag = ""
    user = ""
    query = request.POST.get('q')

    if query:
        post = Post.objects.filter(name__icontains=query)
        tag = Post.objects.filter(tags__title__icontains=query).distinct()
        user = MyUser.objects.filter(username__icontains=query)

    page = request.GET.get('page', 1)
    paginator = Paginator(post, 10)
    pagina = Paginator(user, 10)
    tagpag = Paginator(tag, 4)
    try:
        post_paginator = paginator.get_page(page)
        users_paginator = pagina.get_page(page)
        tag_paginator = tagpag.get_page(page)
    except PageNotAnInteger:
        post_paginator = paginator.page(2)
        users_paginator = pagina.page(2)
        tag_paginator = tagpag.page(2)
    except EmptyPage:
        post_paginator = paginator.page(paginator.num_pages)
        users_paginator = pagina.page(pagina.num_pages)
        tag_paginator = tagpag.page(catpag.num_pages)

    context = {
        'post': post_paginator,
        'user': users_paginator,
        'tag': tag_paginator,
    }
    return render(request, 'home/search.html', context)


def ajaxsearch(request):
    post = ""
    user = ""
    query = request.POST.get('searchtext')

    if query:
        post = Post.objects.filter(name__icontains=query)[:5]
        user = MyUser.objects.filter(username__icontains=query)[:5]

    context = {
        'post': post,
        'user': user,
    }
    t=render_to_string('home/se-fi.html', context)
    return JsonResponse({'data':t})


def searchfilter(request):
    post = ""
    user = ""
    tag = ""
    query = request.POST.get('q')
    qf = request.POST.get('f')
    if request.method == 'POST':
        if query:
            if qf == 'post':
                post = Post.objects.filter(name__icontains=query).distinct()
            if qf == 'user':
                user = MyUser.objects.filter(username__icontains=query)
            if qf == 'tag':
                tag = Post.objects.filter(tags__title__icontains=query).distinct()

    page = request.GET.get('page', 1)
    paginator = Paginator(post, 4)
    pagina = Paginator(user, 4)
    tagpag = Paginator(tag, 4)
    try:
        post_paginator = paginator.get_page(page)
        users_paginator = pagina.get_page(page)
        tag_paginator = tagpag.get_page(page)
    except PageNotAnInteger:
        post_paginator = paginator.page(2)
        users_paginator = pagina.page(2)
        tag_paginator = tagpag.page(2)
    except EmptyPage:
        post_paginator = paginator.page(paginator.num_pages)
        users_paginator = pagina.page(pagina.num_pages)
        tag_paginator = tagpag.page(catpag.num_pages)

    context = {
        'post': post_paginator,
        'user': users_paginator,
        'tag': tag_paginator,
    }
    # return JsonResponse(context)
    t=render_to_string('home/search-filter.html', context)
    return JsonResponse({'data':t})


def categoryfilter(request):
    category = ""
    if request.method == 'GET':
        query = request.GET.get('q')
        qf = request.GET.get('f')
        page_number_category = request.GET.get('directspage')
        if query:
            if qf == 'post':
                category = []
                catpo = Post.objects.filter(name__icontains=query)
                for p in catpo:
                    category.append({
                        'price': p.price,
                        'currency': p.currency,
                        'discount': p.discount,
                        'id': h_encode(p.id),
                        'file': f'{p.get_file}'
                    })
            if qf == 'user':
                category = MyUser.objects.filter(username__icontains=query).values('username', 'profile__profileImage', 'name')

            if qf == 'tag':
                category = []
                catpo = Post.objects.filter(tags__title__icontains=query)
                for tp in catpo:
                    category.append({
                        'price': tp.price,
                        'currency': tp.currency,
                        'discount': tp.discount,
                        'id': h_encode(tp.id),
                        'file': f'{tp.get_file}'
                    })

        paginator_category = Paginator(category, 4)

        if paginator_category.num_pages >= int(page_number_category):
            category_data = paginator_category.get_page(page_number_category)

            # Creating the list of data
            category_list = list(category_data)

            return JsonResponse(category_list, safe=False)
        else:
            return JsonResponse({'empty': True}, safe=False)

