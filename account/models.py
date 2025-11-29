import datetime
from django.core.cache import cache
from django.db import models
from django.urls import reverse
from PIL import Image, ImageOps
from phonenumber_field.modelfields import PhoneNumberField
from django.conf import settings
from django.db import models
from django_countries.fields import Country, CountryField, CountryDescriptor

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from notifications.models import Notification

from django.contrib.auth.models import AbstractUser
User = settings.AUTH_USER_MODEL


class MyUser(AbstractUser):
    name = models.CharField(max_length=21)
    username = models.CharField(unique=True, max_length=30)
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = ["name", "username"]


class Profile(models.Model):
    GENDER = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Undefine', 'Undefine'),
    )
    user = models.OneToOneField(MyUser, on_delete=models.CASCADE, related_name='profile')
    coverImage = models.ImageField(default='avatar.png', upload_to="profile_pix", null=True, blank=True)
    profileImage = models.ImageField(default='avatar.png', upload_to="profile_pix")
    bio = models.TextField(max_length=160, blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    joining_date = models.DateTimeField(auto_now_add=True)
    status = models.BooleanField(default=False)
    date_of_birth = models.DateField(auto_now=True)
    gender = models.CharField(max_length=11, choices=GENDER, default='Undefine')
    phone_number = PhoneNumberField()
    address = models.CharField(max_length=30, blank=True, default='', null=True)
    state = models.CharField(max_length=30, blank=True, default='', null=True)
    country = CountryField(default='', null=True)

    def __str__(self):
        return f'{self.user.username} profile'

    @property
    def followers(self):
        return Follow.objects.filter(followers=self.user)

    @property
    def following(self):
        return Follow.objects.filter(following=self.user)

    def last_seen(self):
        return cache.get('seen_%s' % self.user.username)

    def get_absolute_url(self):
        return reverse("profile", kwargs={"username": self.user.username})

    def online(self):
        if self.last_seen():
            now = datetime.datetime.now()
            if now > self.last_seen() + datetime.timedelta(seconds=settings.USER_ONLINE_TIMEOUT):
                return False
            else:
                return True
        else:
            return False

    def save(self, force_insert=False, force_update=False, using=None,
             update_fields=None):
        super().save()

        img = Image.open(self.profileImage.path)
        covimg = Image.open(self.coverImage.path)
        if img.height > 200 or img.width > 200 and covimg.height > 300 or covimg.width > 300:
            img.thumbnail((200, 200))
            img.save(self.profileImage.path)
            covimg.thumbnail((300, 300))
            covimg.save(self.coverImage.path)


class Follow(models.Model):
    following = models.ForeignKey(MyUser, related_name='following', on_delete=models.CASCADE, default=None)
    followers = models.ForeignKey(MyUser, related_name='followers', on_delete=models.CASCADE, default=None)

    def __str__(self):
        return f'{self.followers.username} followed {self.following.username}'

    def follow(sender, instance, *args, **kwargs):
        follow = instance
        sender = follow.following
        follower = follow.followers
        notify = Notification(sender=sender, user=follower, notification_type=3)
        notify.save()

    def unfollow(sender, instance, *args, **kwargs):
        follow = instance
        sender = follow.following
        follower = follow.followers

        notify = Notification.objects.filter(sender=sender, user=follower, notification_type=3)
        notify.delete()


post_save.connect(Follow.follow, sender=Follow)
post_delete.connect(Follow.unfollow, sender=Follow)


@receiver(post_save, sender=MyUser)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=MyUser)
def save_profile(sender, instance, **kwargs):
    instance.profile.save()


