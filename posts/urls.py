from django.urls import path
from . import views

app_name = "posts"
urlpatterns = [
    path("", views.post_list, name="list"),
    path("acerca/", views.about, name="about"),
    path("publicaciones/nueva/", views.post_create, name="create"),
    path("publicaciones/<slug:slug>/", views.post_detail, name="detail"),
    path("publicaciones/<slug:slug>/editar/", views.post_update, name="update"),
    path("publicaciones/<slug:slug>/eliminar/", views.post_delete, name="delete"),
]
