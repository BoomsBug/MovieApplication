from django.db import models

# Create your models here.

# Importing default models plus adding the
# ability for the user to write a description
# and upload an avatar image

from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    bio = models.TextField(blank=True)
    avatar_url = models.URLField(blank=True)