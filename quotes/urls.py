from django.urls import path

from . import views

urlpatterns = [
    path("quotes/", views.quote_collection, name="quote-collection"),
    path("quotes/random/", views.quote_random, name="quote-random"),
]
