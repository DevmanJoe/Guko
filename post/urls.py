from django.urls import path, register_converter
from . import views
from .utils import HashIdConverter
from django.contrib.auth import views as auth_views

register_converter(HashIdConverter, "hashid")

urlpatterns = [
    path('', views.post_list, name='home'),
    path('following-post', views.following_post, name='following-post'),
    path('post/<hashid:pk>/delete/', views.PostDeleteView, name='post-delete'),
    path('post/<hashid:pk>/update/', views.PostUpdateView, name='post-update'),
    path('comment/<int:pk>/update/', views.CommentUpdateView, name='comment-update'),
    path('comment/delete/', views.DeleteComment, name='delete-comment'),
    path('favourite_list/', views.FavouritePostList, name='favourite-list'),
    path('suggestions', views.suggestions, name='suggestions'),
    path('<hashid:pk>/', views.post_detail, name='post-detail'),
    path('favourite', views.favourite_post, name='favourite-post'),
    path('like', views.like_post, name='like'),
    path('like-comment', views.like_comment, name='like-comment'),
    path('search', views.search, name='search'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view
    (template_name='home/password_reset_complete.html'),
         name='password_reset_complete'),
    path('searchfilter', views.searchfilter, name='search-filter'),
    path('ajaxsearch', views.ajaxsearch, name='ajaxsearch'),
    path('categoryfilter', views.categoryfilter, name='categoryfilter'),
    path('post', views.post_form, name='post-form'),
    path('tags/<title>/', views.Tags, name='tags'),
]
