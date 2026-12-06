from django.test import TestCase

# Create your tests here.

from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from movies.models import Movie
from .forms import ReviewForm
from .models import Review

User = get_user_model()
PW = 'pw-12345-test'


def make_movie(tmdb_id, title, **kwargs):
    return Movie.objects.create(tmdb_id=tmdb_id, title=title, **kwargs)


def make_review(user, movie, rating):
    return Review.objects.create(
        user=user, movie=movie, rating=rating, watched_at=date(2026, 1, 1)
    )


class ReviewFormTests(TestCase):
    def data(self, rating):
        return {'rating': rating, 'review_text': '', 'watched_at': '2026-01-01'}

    def test_out_of_range_ratings_rejected(self):
        for bad in (0, 11, 50, -3):
            self.assertFalse(ReviewForm(self.data(bad)).is_valid(), f"{bad} should be rejected")

    def test_valid_ratings_accepted(self):
        for good in (1, 5, 10):
            self.assertTrue(ReviewForm(self.data(good)).is_valid(), f"{good} should be accepted")


class WatchlistTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password=PW)
        self.client.login(username='alice', password=PW)

    def titles(self, query=''):
        response = self.client.get(reverse('watchlist') + query)
        self.assertEqual(response.status_code, 200)
        return [r.movie.title for r in response.context['reviews']]

    def test_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('watchlist'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_only_shows_own_reviews(self):
        bob = User.objects.create_user('bob', password=PW)
        make_review(self.user, make_movie(1, 'Mine'), 8)
        make_review(bob, make_movie(2, 'Not Mine'), 9)
        self.assertEqual(self.titles(), ['Mine'])

    def test_default_sort_is_my_rating_highest_first(self):
        make_review(self.user, make_movie(1, 'Low'), 3)
        make_review(self.user, make_movie(2, 'High'), 9)
        make_review(self.user, make_movie(3, 'Mid'), 6)
        self.assertEqual(self.titles(), ['High', 'Mid', 'Low'])

    def test_direction_can_be_flipped(self):
        make_review(self.user, make_movie(1, 'Low'), 3)
        make_review(self.user, make_movie(2, 'High'), 9)
        self.assertEqual(self.titles('?sort=my_rating&dir=asc'), ['Low', 'High'])

    def test_title_sort_ignores_case(self):
        for i, title in enumerate(['banana', 'Apple', 'cherry']):
            make_review(self.user, make_movie(i, title), 5)
        self.assertEqual(self.titles('?sort=title&dir=asc'), ['Apple', 'banana', 'cherry'])

    def test_release_date_sort(self):
        make_review(self.user, make_movie(1, 'Old', release_date=date(1999, 1, 1)), 5)
        make_review(self.user, make_movie(2, 'New', release_date=date(2020, 1, 1)), 5)
        self.assertEqual(self.titles('?sort=release_date&dir=desc'), ['New', 'Old'])

    def test_unscored_movies_always_sort_last(self):
        make_review(self.user, make_movie(1, 'A', imdb_rating=8.0), 5)
        make_review(self.user, make_movie(2, 'B', imdb_rating=6.0), 5)
        make_review(self.user, make_movie(3, 'C'), 5)  # no IMDb score
        self.assertEqual(self.titles('?sort=imdb&dir=desc'), ['A', 'B', 'C'])
        self.assertEqual(self.titles('?sort=imdb&dir=asc'), ['B', 'A', 'C'])

    def test_genre_filter_matches_one_genre_within_a_list(self):
        make_review(self.user, make_movie(1, 'Sci-fi Drama', genre='Science Fiction, Drama'), 5)
        make_review(self.user, make_movie(2, 'Funny', genre='Comedy'), 5)
        self.assertEqual(self.titles('?genre=Drama'), ['Sci-fi Drama'])

    def test_genre_dropdown_lists_each_genre_once(self):
        make_review(self.user, make_movie(1, 'One', genre='Science Fiction, Drama'), 5)
        make_review(self.user, make_movie(2, 'Two', genre='Drama'), 5)
        response = self.client.get(reverse('watchlist'))
        self.assertEqual(response.context['genres'], ['Drama', 'Science Fiction'])

    def test_unknown_sort_key_falls_back_safely(self):
        make_review(self.user, make_movie(1, 'Only'), 5)
        self.assertEqual(self.titles('?sort=nonsense&dir=sideways'), ['Only'])

    def test_clicking_active_sort_flips_its_direction(self):
        make_review(self.user, make_movie(1, 'Only'), 5)
        response = self.client.get(reverse('watchlist'))  # default: my_rating desc
        active = [link for link in response.context['sort_links'] if link['active']][0]
        self.assertIn('dir=asc', active['url'])


class DeleteReviewTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PW)
        self.bob = User.objects.create_user('bob', password=PW)
        self.movie = make_movie(1, 'Shared Film')
        self.client.login(username='alice', password=PW)

    def test_owner_can_delete(self):
        make_review(self.alice, self.movie, 7)
        response = self.client.post(reverse('delete_review', args=[self.movie.id]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Review.objects.count(), 0)

    def test_get_request_is_rejected(self):
        make_review(self.alice, self.movie, 7)
        response = self.client.get(reverse('delete_review', args=[self.movie.id]))
        self.assertEqual(response.status_code, 405)
        self.assertEqual(Review.objects.count(), 1)

    def test_cannot_delete_someone_elses_review(self):
        make_review(self.bob, self.movie, 7)
        response = self.client.post(reverse('delete_review', args=[self.movie.id]))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(Review.objects.count(), 1)

    def test_anonymous_cannot_delete(self):
        make_review(self.alice, self.movie, 7)
        self.client.logout()
        response = self.client.post(reverse('delete_review', args=[self.movie.id]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Review.objects.count(), 1)