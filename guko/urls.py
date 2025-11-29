from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
from account import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('post.urls')),
    path('chat/', include('chat.urls')),
    path('<str:username>/', views.profile, name='profile'),
    path('account/', include('account.urls')),
    path('notifications/', include('notifications.urls')),
]

if settings.DEBUG:
    urlpatterns = urlpatterns + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns = urlpatterns + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
