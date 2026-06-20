

from django.urls import path
from . import views

urlpatterns = [
    path('search/', views.search, name='movie_search'),
    path('save/<int:tmdb_id>/', views.save_movie, name='save_movie'),
    path('<int:movie_id>/', views.movie_detail, name='movie_detail'),
]