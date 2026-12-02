from django.urls import path
from . import views

urlpatterns = [
    path("reporters/", views.reporters_api, name="reporters-api"),
    path("issues/", views.issues_api, name="issues-api"),
]