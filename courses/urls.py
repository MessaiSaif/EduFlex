from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("cours/", views.course_list, name="course_list"),
    path("cours/<int:course_id>/", views.course_detail, name="course_detail"),
    path("cours/<int:course_id>/inscrire/", views.enroll_course, name="enroll_course"),
    path("module/<int:module_id>/terminer/", views.toggle_module_complete, name="toggle_module_complete"),
]
