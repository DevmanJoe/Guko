import datetime
import os

from django.core.cache import cache
from django.db import models
from django.urls import reverse
from PIL import Image, ImageOps
from django.db import models
from pathlib import Path

from django.db.models.signals import post_save, post_delete
from django.utils.text import slugify
import uuid
from notifications.models import Notification

from django.contrib.sites.shortcuts import get_current_site
from django.contrib.contenttypes.fields import GenericRelation
from .utils import h_encode
from account.models import Follow
from guko.settings import AUTH_USER_MODEL
User = AUTH_USER_MODEL


class Tag(models.Model):
    title = models.CharField(max_length=75, verbose_name='Tag')

    class Meta:
        verbose_name = 'Tag'
        verbose_name_plural = 'Tags'

    def get_absolute_url(self):
        return reverse('tags', args=[self.title])

    def __str__(self):
        return self.title


class ViewCount(models.Model):
    ip = models.CharField(max_length=50)


class Mage(models.Model):
    file = models.FileField(upload_to="product_pic", blank=True, null=True)

    def save(self, force_insert=False, force_update=False, using=None,
             update_fields=None):
        super().save()

        p = f'{self.file.path}'

        if 'jpg' in p or 'gif' in p or 'jpng' in p or 'png' in p:
            img = Image.open(p)
            if img.height > 300 or img.width > 300:
                img.thumbnail((300, 300))
                img.save(self.file.path)


class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='author')
    file = models.ManyToManyField(Mage, default=None, blank=True)
    content = models.TextField(blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)
    tags = models.ManyToManyField(Tag, related_name="tags", blank=True)
    views = models.ManyToManyField(ViewCount, related_name="views", blank=True)
    likes = models.ManyToManyField(User, related_name="likes", blank=True)
    favourite = models.ManyToManyField(User, related_name="favourite", blank=True)

    class Meta:
        ordering = ['-date']

    @property
    def get_file(self):
        ca = ''
        po = Post.objects.filter(id=self.id).values('file__file')
        for p in po:
            ca = p['file__file']
        return ca

    def total_views(self):
        return self.views.count()

    def total_likes(self):
        return self.likes.count()

    def total_comments(self):
        return Comment.objects.filter(post=self).count()

    def get_hashid(self):
        return h_encode(self.id)

    def total_favourite(self):
        return self.favourite.count()

    def get_absolute_url(self):
        return reverse('post-detail', kwargs={'pk': self.pk})


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None)
    content = models.TextField(max_length=200, blank=True, null=True)
    comment_media = models.ImageField(upload_to='comment-media', blank=True, null=True, default=None)
    comment_likes = models.ManyToManyField(User, blank=True, related_name='comment_likes')
    reply = models.ForeignKey('Comment', on_delete=models.CASCADE, related_name='replies', null=True, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def total_comment_likes(self):
        return self.comment_likes.count()

    @property
    def image_url(self):
        if self.comment_media and hasattr(self.comment_media, 'url'):
            return self.comment_media.url


class CommentLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_comment_like')
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='comment_like')


class Likes(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_like')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='post_like')

    def user_liked_post(sender, instance, *args, **kwargs):
        like = instance
        post = like.post
        sender = like.user
        notify = Notification(post=post, sender=sender, user=post.user, notification_type=1)
        notify.save()

    def user_unlike_post(sender, instance, *args, **kwargs):
        like = instance
        post = like.post
        sender = like.user

        notify = Notification.objects.filter(post=post, sender=sender, notification_type=1)
        notify.delete()


post_save.connect(Likes.user_liked_post, sender=Likes)
post_delete.connect(Likes.user_unlike_post, sender=Likes)


class Favourite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_favourite')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='post_favourite')

    def user_favourite_post(sender, instance, *args, **kwargs):
        favourite = instance
        post = favourite.post
        sender = favourite.user
        notify = Notification(post=post, sender=sender, user=post.user, notification_type=6)
        notify.save()

    def user_unfavourite_post(sender, instance, *args, **kwargs):
        favourite = instance
        post = favourite.post
        sender = favourite.user

        notify = Notification.objects.filter(post=post, sender=sender, notification_type=6)
        notify.delete()


post_save.connect(Favourite.user_favourite_post, sender=Favourite)
post_delete.connect(Favourite.user_unfavourite_post, sender=Favourite)



