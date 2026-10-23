
from django.urls import path
from . import views

urlpatterns = [
    path("users/<str:action>/", views.users),
    path("teams/<str:action>/", views.teams),
    path("boards/<str:action>/", views.boards),
]
