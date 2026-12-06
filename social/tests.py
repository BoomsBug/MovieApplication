from django.test import TestCase

# Create your tests here.

from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from movies.models import Movie
from reviews.models import Review
from .models import Follow
from .views import friends_loved

User = get_user_model()
PW = 'pw-12345-test'


def review(user, title, rating, tmdb_id):
    movie, _ = Movie.objects.get_or_create(tmdb_id=tmdb_id, defaults={'title': title})
    return Review.objects.create(user=user, movie=movie, rating=rating, watched_at=date(2026, 1, 1))


class FollowTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PW)
        self.bob = User.objects.create_user('bob', password=PW)
        self.client.login(username='alice', password=PW)

    def test_follow_creates_relationship(self):
        response = self.client.post(reverse('follow', args=['bob']))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Follow.objects.filter(follower=self.alice, followee=self.bob).exists())

    def test_following_twice_does_not_duplicate(self):
        self.client.post(reverse('follow', args=['bob']))
        self.client.post(reverse('follow', args=['bob']))
        self.assertEqual(Follow.objects.count(), 1)

    def test_cannot_follow_yourself(self):
        self.client.post(reverse('follow', args=['alice']))
        self.assertEqual(Follow.objects.count(), 0)

    def test_get_request_does_not_follow(self):
        self.client.get(reverse('follow', args=['bob']))
        self.assertEqual(Follow.objects.count(), 0)

    def test_unfollow_removes_relationship(self):
        Follow.objects.create(follower=self.alice, followee=self.bob)
        self.client.post(reverse('unfollow', args=['bob']))
        self.assertEqual(Follow.objects.count(), 0)

    def test_profile_page_loads(self):
        response = self.client.get(reverse('profile', args=['bob']))
        self.assertEqual(response.status_code, 200)


class FeedTests(TestCase):
    def test_feed_only_shows_people_you_follow(self):
        alice = User.objects.create_user('alice', password=PW)
        bob = User.objects.create_user('bob', password=PW)
        carol = User.objects.create_user('carol', password=PW)
        Follow.objects.create(follower=alice, followee=bob)
        review(bob, 'Bobs Pick', 9, 1)
        review(carol, 'Carols Pick', 9, 2)

        self.client.login(username='alice', password=PW)
        response = self.client.get(reverse('feed'))
        titles = [r.movie.title for r in response.context['reviews']]
        self.assertEqual(titles, ['Bobs Pick'])


class FriendsLovedTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PW)
        self.bob = User.objects.create_user('bob', password=PW)
        self.carol = User.objects.create_user('carol', password=PW)
        Follow.objects.create(follower=self.alice, followee=self.bob)

    def loved(self):
        return [m.title for m in friends_loved(self.alice)]

    def test_includes_films_friends_rated_8_or_higher(self):
        review(self.bob, 'Great Film', 8, 1)
        self.assertEqual(self.loved(), ['Great Film'])

    def test_ignores_ratings_below_8(self):
        review(self.bob, 'Okay Film', 7, 1)
        self.assertEqual(self.loved(), [])

    def test_excludes_films_you_already_logged(self):
        review(self.bob, 'Seen It', 9, 1)
        review(self.alice, 'Seen It', 5, 1)
        self.assertEqual(self.loved(), [])

    def test_ignores_people_you_do_not_follow(self):
        review(self.carol, 'Strangers Pick', 10, 1)
        self.assertEqual(self.loved(), [])

    def test_ranks_by_number_of_friends_who_loved_it(self):
        Follow.objects.create(follower=self.alice, followee=self.carol)
        review(self.bob, 'Popular', 9, 1)
        review(self.carol, 'Popular', 9, 1)
        review(self.bob, 'Niche', 9, 2)
        self.assertEqual(self.loved(), ['Popular', 'Niche'])

    def test_empty_when_following_nobody(self):
        Follow.objects.all().delete()
        review(self.bob, 'Great Film', 10, 1)
        self.assertEqual(self.loved(), [])