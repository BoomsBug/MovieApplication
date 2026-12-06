import requests
from django.conf import settings

def fetch_omdb_scores(imdb_id):
    """
    Return a dict with imdb_rating and/or rt_score, or {} if unavailable.
    """
    if not imdb_id:
        return {}
    try:
        response = requests.get(
            "https://www.omdbapi.com/",
            params={"i": imdb_id, "apikey": settings.OMDB_API_KEY},
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()
    except Exception:
        return {}

    if data.get("Response") == "False":
        return {}

    scores = {}

    imdb = data.get("imdbRating")
    if imdb and imdb != "N/A":
        try:
            scores["imdb_rating"] = float(imdb)
        except ValueError:
            pass

    for rating in data.get("Ratings", []):
        if rating.get("Source") == "Rotten Tomatoes":
            try:
                scores["rt_score"] = int(rating["Value"].rstrip("%"))
            except ValueError:
                pass

    return scores