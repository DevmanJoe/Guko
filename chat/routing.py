from django.urls import path
from .consumers import *

websocket_urlpatterns = [
    path("chat/<username>", ChatroomConsumer.as_asgi()),
]
