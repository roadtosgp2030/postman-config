from django.urls import path

from . import views

urlpatterns = [
    path("habits/", views.habit_create, name="habit-create"),
    path("habits/<int:pk>/checkin/", views.habit_checkin, name="habit-checkin"),
    path("habits/<int:pk>/streak/", views.habit_streak, name="habit-streak"),
]
