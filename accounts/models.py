from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    phone_number = models.CharField(max_length=15, default='', blank=True)
    full_address = models.TextField(default='', blank=True)

    def __str__(self):
        return self.email