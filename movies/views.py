from django.shortcuts import render

# Create your views here.


from django.shortcuts import render
from .tmdb import search_movies
from .models import Movie

# TMBD Search
def search(request):
    query = request.GET.get('q', '')
    results = []
    if query:
        results = search_movies(query)
    return render(request, 'movies/search.html', {'results': results, 'query': query})

# Saves the data from the selected movie to local database
def save_movie(request, tmdb_id):
    from .tmdb import search_movies
    import requests
    from django.conf import settings
    from django.shortcuts import redirect

    response = requests.get(
        f"https://api.themoviedb.org/3/movie/{tmdb_id}",
        params={"api_key": settings.TMDB_API_KEY}
    )
    data = response.json()

    movie, created = Movie.objects.get_or_create(
        tmdb_id=tmdb_id,
        defaults={
            'title': data.get('title', ''),
            'release_date': data.get('release_date') or None,
            'genre': ', '.join(g['name'] for g in data.get('genres', [])),
            'overview': data.get('overview', ''),
            'poster_path': data.get('poster_path', ''),
            'box_office': data.get('revenue') or None,
        }
    )
    return redirect('movie_detail', movie_id=movie.id)

# Displays a saved movie from my database
def movie_detail(request, movie_id):
    movie = Movie.objects.get(id=movie_id)
    return render(request, 'movies/detail.html', {'movie': movie})