from django.shortcuts import render, redirect
from django.template import loader
from django.http import HttpResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from notifications.models import Notification
from django.http.response import JsonResponse
from account.templatetags.custom_tag import conv
from django.contrib.auth.decorators import login_required


def ReadAll(request):
	user = request.user
	Notification.objects.filter(user=user, is_read=False).update(is_read=True)
	return redirect('show-notifications')


def DeletAll(request):
	user = request.user
	Notification.objects.filter(user=user).delete()
	return redirect('show-notifications')


def ReadNotification(request, noti_id):
	user = request.user
	# = Notification.objects.filter(user=user).order_by('-date')
	Notification.objects.filter(id=noti_id, user=user, is_read=False).update(is_read=True)
	return JsonResponse({'read': 'read notifications'})


@login_required
def ShowNOtifications(request):
	user = request.user
	notifications = Notification.objects.filter(user=user).order_by('-date')
	Notification.objects.filter(user=user, is_seen=False).update(is_seen=True)

	page = request.GET.get('page', 1)
	paginator = Paginator(notifications, 5)
	try:
		users_paginator = paginator.get_page(page)
	except PageNotAnInteger:
		users_paginator = paginator.page(1)
	except EmptyPage:
		users_paginator = paginator.page(paginator.num_pages)

	context = {
		'notifications': users_paginator,
	}

	return render(request, 'notifications/notifications.html', context)

@login_required
def DeleteNotification(request, noti_id):
	user = request.user
	Notification.objects.filter(id=noti_id, user=user).delete()
	return JsonResponse({'deleted': 'good'})


def CountNotifications(request):
	count_notifications = 0
	if request.user.is_authenticated:
		count_notifications = Notification.objects.filter(user=request.user, is_seen=False).count()

	return JsonResponse({'count_notifications': conv(count_notifications)})


