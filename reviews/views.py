from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from movies.models import Movie
from .models import Review
from .forms import ReviewForm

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
    return render(request, 'reviews/review_form.html', {'form': form, 'movie': movie})


SORT_OPTIONS = {
    'title': 'movie__title',
    'release_date': 'movie__release_date',
    'imdb': '-movie__imdb_rating',
    'rt': '-movie__rt_score',
    'box_office': '-movie__box_office',
    'genre': 'movie__genre',
    'my_rating': '-rating',
}

@login_required
def watchlist(request): # Show all reviews of the current user
    sort_key = request.GET.get('sort', 'my_rating')
    order = SORT_OPTIONS.get(sort_key, '-rating')
    
    # Query Reviews
    reviews = Review.objects.filter(user=request.user).select_related('movie').order_by(order)
    return render(request, 'reviews/watchlist.html', {
        'reviews': reviews,
        'current_sort': sort_key,
    })