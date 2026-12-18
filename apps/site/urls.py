from django.urls import path

from apps.debate import views as debate_views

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
    path("debate/", debate_views.overview, name="debate"),
    path("debate/noticias/", debate_views.news_page, name="debate_news"),
    path("debate/paises/", debate_views.country_list, name="debate_countries"),
    path(
        "debate/paises/<str:code>/",
        debate_views.country_detail,
        name="debate_country",
    ),
    path(
        "debate/temas/<slug:slug>/",
        debate_views.topic_detail,
        name="debate_topic",
    ),
    path(
        "debate/temas/<slug:slug>/reportar/",
        debate_views.report_post,
        name="debate_report",
    ),
    path("preguntas/", views.questions, name="questions"),
    path("buscar/", views.search, name="search"),
]
