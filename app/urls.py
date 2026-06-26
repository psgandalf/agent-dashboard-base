from django.urls import path

from labb.shortcuts import set_theme_view

from . import views

app_name = "app"

urlpatterns = [
    # Your app's primary page is served here, at the site root. Replace the
    # placeholder `home` view with your main page (e.g. a list view).
    path("", views.home, name="home"),
    path("set-theme/", set_theme_view, name="set_theme"),
]
