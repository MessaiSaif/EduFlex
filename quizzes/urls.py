from django.urls import path

from . import views

urlpatterns = [
    path("<int:quiz_id>/", views.quiz_take, name="quiz_take"),
    path("tentatives/<int:tentative_id>/", views.quiz_result, name="quiz_result"),
]
