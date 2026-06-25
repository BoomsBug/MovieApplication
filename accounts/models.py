from django.db import models

# Create your models here.

# Importing default models plus adding the
# ability for the user to write a description
# and upload an avatar image

from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    bio = models.TextField(blank=True)

    # Stores uploaded images into the avatars folder in media
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    # A set display name, otherwise just use username
    display_name = models.CharField(max_length=60, blank=True)
    location = models.CharField(max_length=100, blank=True)
    favourite_genre = models.CharField(max_length=50, blank=True)

    def get_display_name(self):
        return self.display_name if self.display_name else self.username