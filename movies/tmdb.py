import requests
from django.conf import settings

# This will raise an error instead of giving bad data
# if the API call does not work as intended

BASE_URL = "https://api.themoviedb.org/3"

def search_movies(query):
    response = requests.get(
        f"{BASE_URL}/search/movie",
        params={
            "api_key": settings.TMDB_API_KEY,
            "query": query,
        }
    )
    response.raise_for_status()
    return response.json()["results"]