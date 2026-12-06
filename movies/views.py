from django.shortcuts import render
from .omdb import fetch_omdb_scores

# Create your views here.
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.conf import settings
from .models import Movie
from .tmdb import search_movies
from django.db.models import Avg, Count
from reviews.models import Review

# TMBD Search, login_required forces anonymous users to login when trying to view movie page
@login_required
def search(request):
    query = request.GET.get('q', '')
    results = []
    error = None
    if query:
        try:
            results = search_movies(query)
        except Exception:
            error = "Couldn't reach TMBD right now - please try again in a moment."
    return render(request, 'movies/search.html', {
        'results': results,
        'query': query,
        'error':error
    })

# Saves the data from the selected movie to local database
# login_required forces anonymous users to login when trying to view movie page
# require_post ONLY ACCEPT POST REQUESTS
@login_required
@require_POST
def save_movie(request, tmdb_id):
    try:
        response = requests.get(
            f"https://api.themoviedb.org/3/movie/{tmdb_id}",
            params={"api_key": settings.TMDB_API_KEY},
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()
    except Exception:
        return redirect('movie_search')

    imdb_id = data.get('imdb_id') or ''
    scores = fetch_omdb_scores(imdb_id)

    movie, created = Movie.objects.get_or_create(
        tmdb_id=tmdb_id,
        defaults={
            'title': data.get('title', ''),
            'release_date': data.get('release_date') or None,
            'genre': ', '.join(g['name'] for g in data.get('genres', [])),
            'overview': data.get('overview', ''),
            'poster_path': data.get('poster_path', ''),
            'box_office': data.get('revenue') or None,
            'imdb_id': imdb_id,
            **scores,
        }
    )
    # **scores unpacks the dict, so imdb_rating and rt_score are included only when OMDB returned them.
    return redirect('movie_detail', movie_id=movie.id)

# Displays a saved movie reviews from my database
# login_required forces anonymous users to login when trying to view movie page
@login_required
def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    my_review = Review.objects.filter(user=request.user, movie=movie).first()

    following_ids = request.user.following.values_list('followee_id', flat=True)
    friend_reviews = (
        Review.objects
        .filter(movie=movie, user_id__in=following_ids)
        .select_related('user')
        .order_by('-created_at')
    )

    community = Review.objects.filter(movie=movie).aggregate(
        avg=Avg('rating'), count=Count('id')
    )

    return render(request, 'movies/detail.html', {
        'movie': movie,
        'my_review': my_review,
        'friend_reviews': friend_reviews,
        'community': community,
    })