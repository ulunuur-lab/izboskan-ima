from django.urls import path

from . import views

app_name = "school"

urlpatterns = [
    path("", views.home, name="home"),
    path("qabul/", views.admissions, name="admissions"),
    path("yangiliklar/", views.news_list, name="news"),
    path("yangiliklar/<slug:slug>/", views.news_detail, name="news_detail"),
    path("tadbirlar/", views.events, name="events"),
    path("yonalishlar/", views.programs, name="programs"),
    path("yonalishlar/<int:pk>/", views.program_detail, name="program"),
    path("rahbariyat/", views.people, {"kind": "leader"}, name="leadership"),
    path("oqituvchilar/", views.people, {"kind": "teacher"}, name="teachers"),
    path("galereya/", views.gallery, name="gallery"),
    path("galereya/<int:pk>/", views.album, name="album"),
    path("hujjatlar/", views.documents, name="documents"),
    path("aloqa/", views.contact, name="contact"),
    path("p/<slug:slug>/", views.page, name="page"),
]
