from django.test import TestCase

# Create your tests here.

from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Movie
from .omdb import fetch_omdb_scores

User = get_user_model()
PW = 'pw-12345-test'

TMDB_DETAIL = {
    'title': 'Test Film',
    'release_date': '2017-10-04',
    'genres': [{'name': 'Drama'}, {'name': 'Science Fiction'}],
    'overview': 'A test.',
    'poster_path': '/poster.jpg',
    'revenue': 1234567,
    'imdb_id': 'tt0000001',
}


def fake_response(payload):
    response = MagicMock()
    response.json.return_value = payload
    response.raise_for_status.return_value = None
    return response


class SaveMovieTests(TestCase):
    def setUp(self):
        User.objects.create_user('alice', password=PW)
        self.client.login(username='alice', password=PW)
        self.url = reverse('save_movie', args=[550])

    def test_requires_login(self):
        self.client.logout()
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Movie.objects.count(), 0)

    def test_rejects_get_requests(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    @patch('movies.views.fetch_omdb_scores', return_value={'imdb_rating': 8.0, 'rt_score': 88})
    @patch('movies.views.requests.get', return_value=fake_response(TMDB_DETAIL))
    def test_saves_movie_with_scores(self, _tmdb, _omdb):
        response = self.client.post(self.url)
        movie = Movie.objects.get(tmdb_id=550)
        self.assertRedirects(response, reverse('movie_detail', args=[movie.id]), fetch_redirect_response=False)
        self.assertEqual(movie.title, 'Test Film')
        self.assertEqual(movie.genre, 'Drama, Science Fiction')
        self.assertEqual(movie.imdb_rating, 8.0)
        self.assertEqual(movie.rt_score, 88)

    @patch('movies.views.fetch_omdb_scores', return_value={})
    @patch('movies.views.requests.get', return_value=fake_response(TMDB_DETAIL))
    def test_saving_twice_does_not_duplicate(self, _tmdb, _omdb):
        self.client.post(self.url)
        self.client.post(self.url)
        self.assertEqual(Movie.objects.count(), 1)

    @patch('movies.views.requests.get', side_effect=Exception('TMDB is down'))
    def test_tmdb_failure_is_handled(self, _tmdb):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse('movie_search'), fetch_redirect_response=False)
        self.assertEqual(Movie.objects.count(), 0)


class OmdbTests(TestCase):
    @patch('movies.omdb.requests.get')
    def test_parses_imdb_and_rotten_tomatoes(self, mock_get):
        mock_get.return_value = fake_response({
            'Response': 'True',
            'imdbRating': '8.0',
            'Ratings': [{'Source': 'Rotten Tomatoes', 'Value': '88%'}],
        })
        self.assertEqual(fetch_omdb_scores('tt1'), {'imdb_rating': 8.0, 'rt_score': 88})

    @patch('movies.omdb.requests.get')
    def test_na_values_are_skipped(self, mock_get):
        mock_get.return_value = fake_response({'Response': 'True', 'imdbRating': 'N/A', 'Ratings': []})
        self.assertEqual(fetch_omdb_scores('tt1'), {})

    @patch('movies.omdb.requests.get')
    def test_unknown_movie_returns_empty(self, mock_get):
        mock_get.return_value = fake_response({'Response': 'False', 'Error': 'Incorrect IMDb ID.'})
        self.assertEqual(fetch_omdb_scores('tt1'), {})

    @patch('movies.omdb.requests.get', side_effect=Exception('network down'))
    def test_network_error_returns_empty(self, _get):
        self.assertEqual(fetch_omdb_scores('tt1'), {})

    @patch('movies.omdb.requests.get')
    def test_missing_imdb_id_skips_the_request(self, mock_get):
        self.assertEqual(fetch_omdb_scores(''), {})
        mock_get.assert_not_called()