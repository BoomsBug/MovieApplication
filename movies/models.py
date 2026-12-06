from django.db import models

# Create your models here.

from django.db import models

# A movie stored in the database
class Movie(models.Model):
    # Unique movie id
    tmdb_id = models.IntegerField(unique=True)

    imdb_id = models.CharField(max_length=20, blank=True)

    # Movie title (max 255 chars)
    title = models.CharField(max_length=255)
    # Release date (null=true allows vals to be empty,
    # blank=true allows field to be left empty in forms
    release_date = models.DateField(null=True, blank=True)
    genre = models.CharField(max_length=100, blank=True)
    # Plot summary
    overview = models.TextField(blank=True)
    # Poster image path to use in our URL
    poster_path = models.CharField(max_length=255, blank=True)
    imdb_rating = models.FloatField(null=True, blank=True)
    # Rotten Tomatoes Score
    rt_score = models.IntegerField(null=True, blank=True)
    # Box office revenue
    box_office = models.BigIntegerField(null=True, blank=True)

    def __str__(self):
        return self.title

    @property
    def poster_url(self):
        if self.poster_path:
            return f"https://image.tmdb.org/t/p/w500{self.poster_path}"
        return ""