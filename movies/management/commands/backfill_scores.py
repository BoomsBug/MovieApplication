import requests
from django.conf import settings
from django.core.management.base import BaseCommand
from movies.models import Movie
from movies.omdb import fetch_omdb_scores

class Command(BaseCommand):
    help = "Fetch IMDb and Rotten Tomatoes scores for saved movies"

    def handle(self, *args, **options):
        for movie in Movie.objects.all():
            if not movie.imdb_id:
                try:
                    r = requests.get(
                        f"https://api.themoviedb.org/3/movie/{movie.tmdb_id}",
                        params={"api_key": settings.TMDB_API_KEY},
                        timeout=5,
                    )
                    r.raise_for_status()
                    movie.imdb_id = r.json().get("imdb_id") or ""
                except Exception:
                    self.stdout.write(f"Skipped {movie.title} (TMDB lookup failed)")
                    continue

            scores = fetch_omdb_scores(movie.imdb_id)
            for field, value in scores.items():
                setattr(movie, field, value)
            movie.save()
            self.stdout.write(f"Updated {movie.title}: {scores}")