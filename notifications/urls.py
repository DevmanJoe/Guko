from django.urls import path
from notifications.views import ShowNOtifications, DeleteNotification, ReadNotification, ReadAll, DeletAll
from . import views


urlpatterns = [
    path('noti/', ShowNOtifications, name='show-notifications'),
    path('readall/', ReadAll, name='readall-notifications'),
    path('deleteall/', DeletAll, name='deleteall-notifications'),
    path('<noti_id>/delete', DeleteNotification, name='delete-notification'),
    path('noti-count', views.CountNotifications, name='count-notification'),
    path('<noti_id>/read', ReadNotification, name='read-notification'),
]