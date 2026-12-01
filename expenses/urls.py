from django.urls import path

from . import views

urlpatterns = [
    path("expenses/", views.expense_collection, name="expense-collection"),
    path("expenses/summary/", views.expense_summary, name="expense-summary"),
]
