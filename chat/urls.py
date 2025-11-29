from django.urls import path
# from direct.views import Inbox, Directs, DeleteMessage, checkDirects 
from django.views.generic import TemplateView
from . import views


urlpatterns = [
    path('', views.Inbox, name='inbox'),
    path('directs/<username>', views.Directs, name='directs'),
    path('message/<username>', views.ajax_message, name='message'),
    #path('send/', views.SendDirect, name='send_direct'),
    path('loadmore/', views.LoadMore, name='loadmore'),
    path('delete', views.DeleteMessage, name='delete-chat'),
    path('count', views.checkDirects, name='count-chat'),
]
