from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("cours/nouveau/", views.teacher_course_create, name="teacher_course_create"),
    path("cours/<int:course_id>/modifier/", views.teacher_course_edit, name="teacher_course_edit"),
    path("cours/<int:course_id>/supprimer/", views.teacher_course_delete, name="teacher_course_delete"),
    path("cours/<int:course_id>/sections/ajouter/", views.teacher_section_add, name="teacher_section_add"),
    path("sections/<int:section_id>/supprimer/", views.teacher_section_delete, name="teacher_section_delete"),
    path("sections/<int:section_id>/modules/ajouter/", views.teacher_module_add, name="teacher_module_add"),
    path("modules/<int:module_id>/supprimer/", views.teacher_module_delete, name="teacher_module_delete"),
    path("modules/<int:module_id>/contenus/ajouter/", views.teacher_content_add, name="teacher_content_add"),
    path("contenus/<int:content_id>/supprimer/", views.teacher_content_delete, name="teacher_content_delete"),
    path("cours/<int:course_id>/quiz/ajouter/", views.teacher_quiz_create, name="teacher_quiz_create"),
    path("quiz/<int:quiz_id>/", views.teacher_quiz_manage, name="teacher_quiz_manage"),
    path("quiz/<int:quiz_id>/supprimer/", views.teacher_quiz_delete, name="teacher_quiz_delete"),
    path("quiz/<int:quiz_id>/questions/ajouter/", views.teacher_question_add, name="teacher_question_add"),
    path("questions/<int:question_id>/supprimer/", views.teacher_question_delete, name="teacher_question_delete"),
]
