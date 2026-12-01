from django.urls import path

from . import views

urlpatterns = [
    path("todos/", views.todo_collection, name="todo-collection"),
    path("todos/<int:pk>/toggle/", views.todo_toggle, name="todo-toggle"),
]
