from django.urls import path

from labb.shortcuts import set_theme_view

from . import views

app_name = "app"

urlpatterns = [
    path("", views.index, name="index"),
    path("set-theme/", set_theme_view, name="set_theme"),
    # htmx todo demo
    path("todos/", views.todos, name="todos"),
    path("todos/create/", views.todo_create, name="todo_create"),
    path("todos/<int:pk>/toggle/", views.todo_toggle, name="todo_toggle"),
    path("todos/<int:pk>/delete/", views.todo_delete, name="todo_delete"),
    path("todos/<int:pk>/edit/", views.todo_edit, name="todo_edit"),
    path("todos/<int:pk>/update/", views.todo_update, name="todo_update"),
    path("todos/<int:pk>/row/", views.todo_row, name="todo_row"),
]
