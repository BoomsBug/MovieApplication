from django.db import models

# Create your models here.


from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from movies.models import Movie

# Database
class Review(models.Model):
    # One user can have many reviews, if user is deleted then delete reviews,
    # related name allows reverse access
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')

    # One movie can have many reviews
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')

    # Int val with form validation preventing invalid values such as 50/10
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    # Long review text
    review_text = models.TextField(blank=True)
    watched_at = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'movie')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.movie.title} ({self.rating}/10)"