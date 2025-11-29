from django.http import JsonResponse
from django.template.loader import render_to_string

from .forms import *
from chat.models import Message
from post.models import *
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils.html import strip_tags, escape
from account.templatetags.custom_tag import conv
from django.template.defaultfilters import linebreaksbr, urlize
from account.models import MyUser


@login_required
def Inbox(request):
    user = request.user

    msg = Message.objects.filter(Q(sender=request.user)).values('recipient').annotate(last=Max('dati')).order_by('-last')
    usr = []

    for m in msg:
        usr.append({
            'user': MyUser.objects.get(pk=m['recipient']),
            'last': m['last'],
            'body': Message.objects.filter(
                Q(sender=user, recipient__pk=m['recipient']) | Q(recipient=user, sender__pk=m['recipient']))
                .values('body', 'is_read', 'image', 'dati').last(),
            'unread': Message.objects.filter(recipient=user, sender__pk=m['recipient'], is_read=False).count()
        })


    context = {
        'msg': usr,
    }

    return render(request, 'chat/index.html', context)


@login_required
def Directs(request, username):
    user = request.user
    active_direct = MyUser.objects.get(username=username)
    da = datetime.date.today()

    msg = Message.objects.filter(Q(recipient=user, sender=active_direct))
    msg.update(is_read=True)
    directs = msg | Message.objects.filter(Q(recipient=active_direct, sender=user))

    ms = Message.objects.filter(Q(sender=request.user)).values('recipient').annotate(last=Max('dati')).order_by('-last')
    messages = []

    for m in ms:
        messages.append({
            'user': MyUser.objects.get(pk=m['recipient']),
            'last': m['last'],
            'body': Message.objects.filter(
                Q(sender=user, recipient__pk=m['recipient']) | Q(recipient=user, sender__pk=m['recipient']))
                .values('body', 'is_read', 'image', 'dati').last(),
            'unread': Message.objects.filter(recipient=user, sender__pk=m['recipient'], is_read=False).count()
        })

    paginator = Paginator(directs, 10)
    page = request.GET.get('page', paginator.num_pages)
    users_paginator = paginator.get_page(page)

    msg_paginator = Paginator(messages, 1)
    page = request.GET.get('page', msg_paginator.num_pages)
    msg_paginate = msg_paginator.get_page(page)

    form = MsgForm(request.POST)

    context = {
        # 'directs': directs,
        'directs': users_paginator,
        # 'messages': msg_paginate,
        'messages': messages,
        'active_direct': active_direct,
        'msg_form': form,
        'da': da,
    }

    return render(request, 'chat/chat.html', context)


@login_required
def ajax_message(request, username):
    active_direct = MyUser.objects.get(username=username)
    user = request.user
    da = datetime.date.today()
    directs = Message.objects.filter(recipient=user, sender=active_direct, is_read=False).order_by('id').values(
        'id',
        'sender__profile__profileImage',
        'sender__username',
        'recipient__profile__profileImage',
        'recipient__username',
        'body',
        'image',
        'date',
        'time',
        'is_read')

    direct = list(directs)
    directs.update(is_read=True)

    if request.method == 'POST':
        to_user_username = request.POST.get('to_user')
        to_user = MyUser.objects.get(username=username)
        bo = request.POST.get('body')
        image = request.FILES.get('image')
        date = request.POST.get('date')

        if Message.objects.filter(Q(sender=request.user, recipient=active_direct, date=date) | Q(sender=active_direct, recipient=request.user, date=date)).exists():
            date = ''

        body = escape(bo)

        if Message.objects.filter(Q(sender=request.user, recipient=active_direct) | Q(sender=active_direct, recipient=request.user)).exists():
            msg = Message.objects.create(recipient=active_direct, sender=request.user, body=body, date=date, image=image)
        else:
            Message.objects.create(recipient=request.user, sender=active_direct, body='', date='', image='')
            msg = Message.objects.create(recipient=active_direct, sender=request.user, body=body, date=date, image=image)

        direct.append({
            'sender__profile__image': msg.sender.profile.profileImage.url,
            'recipient__profile__image': msg.recipient.profile.profileImage.url,
            'sender__username': msg.sender.username,
            'recipient__username': msg.recipient.username,
            'body': linebreaksbr(urlize(msg.body)),
            'image': msg.image_url,
            'id': msg.id,
            'date': msg.date,
            'day': msg.time,
            'read': msg.is_read
        })

    return JsonResponse(direct, safe=False)


@login_required
def LoadMore(request):
    user = request.user
    directs_data = ''

    if request.method == 'POST':
        username = request.POST.get('username')
        page_number_directs = request.POST.get('directspage')

        msg = Message.objects.filter(Q(recipient=user, sender__username=username))
        directs = msg | Message.objects.filter(Q(recipient__username=username, sender=user))

        # Pagination for directs
        paginator_directs = Paginator(directs, 10)

        if paginator_directs.num_pages >= int(page_number_directs):
            directs_data = paginator_directs.get_page(page_number_directs)

    context = {
        'directs': directs_data,
        'user': user,
    }
    t=render_to_string('chat/load.html', context)
    return JsonResponse({'data':t})


@login_required
def DeleteMessage(request):
    user = request.user
    if request.method == 'POST':
        id = request.POST.get('id')
        d = id.strip('del')
        idd = int(d) + 1
        directs = Message.objects.filter(id=d)
        dir = Message.objects.filter(id=idd)
        ddate = Message.objects.filter(id=d, date='')
        didate = Message.objects.filter(id=idd, date='')

        directs.update(body='', image='', is_read=False)
        dir.update(body='', image='', is_read=False)
        didate.delete()
        ddate.delete()

        return JsonResponse({'deleted': 'good'}, safe=False)


def checkDirects(request):
    directs_count = 0
    if request.user.is_authenticated:
        directs_count = Message.objects.filter(recipient=request.user, is_read=False).count()

    return JsonResponse({'directs_count': conv(directs_count)})
