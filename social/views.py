from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from reviews.models import Review
from .models import Follow

# Gets the project's active user model
User = get_user_model()

# Displays a personalized feed containing reviews
# from users that the current user follows.
@login_required
def feed(request):

    # Find all users the current user follows. Returns a flat list of ids
    following_ids = request.user.following.values_list('followee_id', flat=True)

    # Retrieve reviews from followed users,
    # showing the newest activity first.
    reviews = Review.objects.filter(
        user_id__in=following_ids
    ).select_related('user', 'movie').order_by('-created_at')
    return render(request, 'social/feed.html', {'reviews': reviews})

# Allows users to search for other users
# by username in order to discover profiles.
@login_required
def search_users(request):
    query = request.GET.get('q', '')
    results = []
    if query:
        # Perform a case-insensitive username search
        # while excluding the current user.
        results = User.objects.filter(
            username__icontains=query
        ).exclude(id=request.user.id)
    return render(request, 'social/search_users.html', {
        'results': results,
        'query': query,
    })

# Displays a user's profile, review history,
# and follow statistics.
@login_required
def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    reviews = Review.objects.filter(
        user=profile_user
    ).select_related('movie').order_by('-rating')

    # Determine whether the current user
    # already follows this profile.
    is_following = Follow.objects.filter(
        follower=request.user,
        followee=profile_user
    ).exists()

    # Gather follower/following counts for profile statistics.
    follower_count = profile_user.followers.count()
    following_count = profile_user.following.count()

    return render(request, 'social/profile.html', {
        'profile_user': profile_user,
        'reviews': reviews,
        'is_following': is_following,
        'follower_count': follower_count,
        'following_count': following_count,
    })

# Creates a follow relationship between the
# current user and another user.
@login_required
def follow(request, username):
    followee = get_object_or_404(User, username=username)
    if request.method == 'POST' and followee != request.user:
        Follow.objects.get_or_create(follower=request.user, followee=followee)
    return redirect('profile', username=username)

# Removes an existing follow relationship.
@login_required
def unfollow(request, username):
    followee = get_object_or_404(User, username=username)
    if request.method == 'POST':
        Follow.objects.filter(follower=request.user, followee=followee).delete()
    return redirect('profile', username=username)