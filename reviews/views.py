from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from movies.models import Movie
from .models import Review
from .forms import ReviewForm
from urllib.parse import urlencode
from django.db.models import F
from django.db.models.functions import Lower
from django.views.decorators.http import require_POST

# decorator requiring login to anonymous users
@login_required
def add_review(request, movie_id):

    # Find Movie
    movie = get_object_or_404(Movie, id=movie_id)

    # Check if review exists already first
    existing = Review.objects.filter(user=request.user, movie=movie).first()

    # Handle form submission
    if request.method == 'POST': # New review
        form = ReviewForm(request.POST, instance=existing)

        # Validate form, if invalid redisplay with errors
        if form.is_valid():

            # Stores user and movie before writing to database
            review = form.save(commit=False)

            # Attach user and movie
            review.user = request.user
            review.movie = movie

            # save
            review.save()

            # After saving redirect user back to movie page
            return redirect('movie_detail', movie_id=movie.id)
    else:
        # Get existing form
        form = ReviewForm(instance=existing)

    # Display HTML Page
    return render(request, 'reviews/review_form.html', {
        'form': form,
        'movie': movie,
        'existing':existing,
    })


# key: (label, database field, default direction)
SORT_OPTIONS = {
    'my_rating':    ('My Rating',       'rating',                'desc'),
    'title':        ('Title',           'movie__title',          'asc'),
    'release_date': ('Release Date',    'movie__release_date',   'desc'),
    'imdb':         ('IMDb',            'movie__imdb_rating',    'desc'),
    'rt':           ('Rotten Tomatoes', 'movie__rt_score',       'desc'),
    'box_office':   ('Box Office',      'movie__box_office',     'desc'),
    'genre':        ('Genre',           'movie__genre',          'asc'),
}

@login_required
def watchlist(request):
    # Which sort, and which direction?
    sort_key = request.GET.get('sort', 'my_rating')
    if sort_key not in SORT_OPTIONS:
        sort_key = 'my_rating'
    _label, field, default_dir = SORT_OPTIONS[sort_key]

    direction = request.GET.get('dir', default_dir)
    if direction not in ('asc', 'desc'):
        direction = default_dir

    genre = request.GET.get('genre', '').strip()

    all_reviews = Review.objects.filter(user=request.user).select_related('movie')

    # Genres for the dropdown: split "Science Fiction, Drama" into separate genres
    genres = sorted({
        g.strip()
        for genre_string in all_reviews.values_list('movie__genre', flat=True)
        for g in genre_string.split(',')
        if g.strip()
    })

    reviews = all_reviews
    if genre:
        reviews = reviews.filter(movie__genre__icontains=genre)

    # Sort: case-insensitive for titles, empty values always last
    expr = Lower(field) if sort_key == 'title' else F(field)
    expr = expr.asc(nulls_last=True) if direction == 'asc' else expr.desc(nulls_last=True)
    reviews = reviews.order_by(expr, 'movie__title')

    # Build the sort pills: clicking the active one flips its direction
    sort_links = []
    for key, (label, _field, dflt) in SORT_OPTIONS.items():
        active = key == sort_key
        if active:
            next_dir = 'asc' if direction == 'desc' else 'desc'
        else:
            next_dir = dflt
        params = {'sort': key, 'dir': next_dir}
        if genre:
            params['genre'] = genre
        sort_links.append({
            'label': label,
            'url': '?' + urlencode(params),
            'active': active,
            'arrow': ('↑' if direction == 'asc' else '↓') if active else '',
        })

    return render(request, 'reviews/watchlist.html', {
        'reviews': reviews,
        'total': all_reviews.count(),
        'sort_links': sort_links,
        'current_sort': sort_key,
        'current_dir': direction,
        'current_genre': genre,
        'genres': genres,
    })

# Allow a written review to be deleted, accepts post only b/c it changes data
@login_required
@require_POST
def delete_review(request, movie_id):
    review = get_object_or_404(Review, user=request.user, movie_id=movie_id)
    review.delete()
    return redirect('watchlist')