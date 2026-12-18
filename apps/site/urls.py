from django.urls import path

from . import views


app_name = "site"

urlpatterns = [
    path("", views.home, name="home"),
    path("nosotros/", views.about, name="about"),
    path("eventos/", views.events, name="events"),
    path("voluntariado/", views.volunteer, name="volunteer"),
    path(
        "voluntariado/recursos/<slug:slug>/archivo/",
        views.volunteer_resource_file,
        name="volunteer_resource_file",
    ),
    path("debate/", views.debate, name="debate"),
    path("preguntas/", views.questions, name="questions"),
    path("buscar/", views.search, name="search"),
]
