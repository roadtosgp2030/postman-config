from django.urls import path

from . import views

urlpatterns = [
    path("books/", views.book_collection, name="book-collection"),
    path("books/stats/", views.book_stats, name="book-stats"),
    path("books/<int:pk>/", views.book_detail, name="book-detail"),
]
