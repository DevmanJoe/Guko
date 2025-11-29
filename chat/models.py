from django.db import models
# from django.contrib.auth.models import User
from django.db.models import Max, Q
from PIL import Image, ImageOps
from pathlib import Path
from datetime import date
from django.utils import timezone
from account.models import MyUser as User


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='from_user')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='to_user')
    body = models.CharField(max_length=1000, null=True, blank=True)
    image = models.ImageField(null=True, blank=True, upload_to='msg_pix')
    date = models.CharField(max_length=20, blank=True, null=True)
    dati = models. DateTimeField(auto_now_add=True)
    time = models.TimeField(auto_now=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ("dati",)

    @property
    def image_url(self):
        if self.image and hasattr(self.image, 'url'):
            return self.image.url

    def __str__(self):
        return f'{self.sender.username} sent msg to {self.recipient.username}'

    def save(self, force_insert=False, force_update=False, using=None,
             update_fields=None):
        super().save()

        if self.image:
            p = f'{self.image.path}'
            img = Image.open(self.image.path)
            if img.height > 300 or img.width > 300:
                img.thumbnail((300, 300))
                img.save(self.image.path)



