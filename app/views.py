from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_http_methods

from .models import Todo

# Allowed filter values for the todo list.
FILTERS = ("all", "active", "completed")


def index(request):
    """Welcome page view"""
    return render(request, "pages/index.html")


# --- htmx todo demo -------------------------------------------------------

def _current_filter(request):
    """Read the active filter from the querystring, defaulting to 'all'.

    The filter rides along in the URL on every action so it survives each
    htmx swap regardless of HTTP method (GET/POST/DELETE).
    """
    value = request.GET.get("filter", "all")
    return value if value in FILTERS else "all"


def _main_context(request):
    """Context for the swappable ``#todo-main`` region (list + count + tabs)."""
    active_filter = _current_filter(request)
    todos = Todo.objects.all()
    if active_filter == "active":
        todos = todos.filter(completed=False)
    elif active_filter == "completed":
        todos = todos.filter(completed=True)
    return {
        "todos": todos,
        "filter": active_filter,
        "remaining": Todo.objects.filter(completed=False).count(),
        "total": Todo.objects.count(),
    }


def _render_main(request):
    """Render just the ``#todo-main`` partial (used by every mutation)."""
    return render(request, "pages/_todo_main.html", _main_context(request))


def _item_context(request, todo):
    """Context for a single-row partial; carries the active filter so the
    row's toggle/delete keep the current filter after an inline edit."""
    return {"todo": todo, "filter": _current_filter(request)}


def todos(request):
    """Full todo page, or just the ``#todo-main`` partial for htmx requests
    (the filter tabs use this endpoint to swap the region)."""
    if request.htmx:
        return _render_main(request)
    return render(request, "pages/todos.html", _main_context(request))


@require_http_methods(["POST"])
def todo_create(request):
    title = request.POST.get("title", "").strip()
    if title:
        Todo.objects.create(title=title)
    return _render_main(request)


@require_http_methods(["POST"])
def todo_toggle(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    todo.completed = not todo.completed
    todo.save(update_fields=["completed"])
    return _render_main(request)


@require_http_methods(["DELETE"])
def todo_delete(request, pk):
    Todo.objects.filter(pk=pk).delete()
    return _render_main(request)


def todo_edit(request, pk):
    """Return a single row in edit mode (inline edit form)."""
    todo = get_object_or_404(Todo, pk=pk)
    return render(request, "pages/_todo_edit.html", _item_context(request, todo))


@require_http_methods(["POST"])
def todo_update(request, pk):
    """Save an inline edit and return the row back in display mode."""
    todo = get_object_or_404(Todo, pk=pk)
    title = request.POST.get("title", "").strip()
    if title:
        todo.title = title
        todo.save(update_fields=["title"])
    return render(request, "pages/_todo_item.html", _item_context(request, todo))


def todo_row(request, pk):
    """Return a single row in display mode (used to cancel an inline edit)."""
    todo = get_object_or_404(Todo, pk=pk)
    return render(request, "pages/_todo_item.html", _item_context(request, todo))
