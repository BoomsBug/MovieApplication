from django.urls import path
from . import views

urlpatterns = [
    path('add/<int:movie_id>/', views.add_review, name='add_review'),
    path('my-list/', views.watchlist, name='watchlist'),
]