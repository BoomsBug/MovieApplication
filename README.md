# CineLog

A social movie-rating app built with Django. Search for films, rate and review the ones you've watched, sort your list a dozen ways, and follow friends to see what they think.

## Features

- Accounts with signup, login, and editable profiles (avatar, display name, bio, location, favourite genre)
- Movie search powered by TMDB
- Rate films 1-10 and write reviews; edit or delete them any time
- Personal watchlist sortable by your rating, title, release date, IMDb score, Rotten Tomatoes score, box office, and genre, in either direction, with a genre filter
- Follow other users, browse their profiles, and see a feed of their reviews
- Friends' reviews and the CineLog average rating on every movie page
- "Friends loved these": films your friends rated 8+ that you haven't seen yet

## Tech

Python, Django, SQLite (development), TMDB API, OMDb API.

## Setup (Windows)

1. Clone the repo and open a terminal in the project folder.
2. Create and activate a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Create your `.env` file from the template and fill in your keys:
   ```
   copy .env.example .env
   ```
   - TMDB key: free at https://www.themoviedb.org/ (Settings, then API)
   - OMDb key: free at https://www.omdbapi.com/apikey.aspx
5. Create the database and an admin account:
   ```
   python manage.py migrate
   python manage.py createsuperuser
   ```
6. Start the server and open http://127.0.0.1:8000/:
   ```
   python manage.py runserver
   ```

If you have movies saved without IMDb/Rotten Tomatoes scores, fill them in with:

```
python manage.py backfill_scores
```

## Running the tests

```
python manage.py test
```

## Project layout

| App | Purpose |
|---|---|
| `accounts` | Custom user model, signup/login, profile editing |
| `movies` | TMDB search, saved movies, OMDb scores, movie pages |
| `reviews` | Ratings, reviews, sortable watchlist |
| `social` | Follows, profiles, friend feed, "Friends loved these" |

## Credits

Movie data and images are provided by [TMDB](https://www.themoviedb.org/). Ratings come from [OMDb](https://www.omdbapi.com/). This project uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB.

## Roadmap

- Deployment on a free host
- Cloud storage for avatar uploads