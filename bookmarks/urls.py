from django.urls import path

from . import views

urlpatterns = [
    path("bookmarks/", views.bookmark_collection, name="bookmark-collection"),
    path("bookmarks/<int:pk>/", views.bookmark_detail, name="bookmark-detail"),
]
