from django.test import TestCase
from django.urls import reverse

from .models import Todo

HTMX = {"HTTP_HX_REQUEST": "true"}


class TodoPageTests(TestCase):
    def test_full_page_renders_for_normal_request(self):
        resp = self.client.get(reverse("app:todos"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "<!DOCTYPE html>", html=False)
        self.assertContains(resp, 'id="todo-main"')
        self.assertContains(resp, "What needs doing?")

    def test_htmx_request_returns_partial_only(self):
        resp = self.client.get(reverse("app:todos"), **HTMX)
        self.assertEqual(resp.status_code, 200)
        body = resp.content.decode()
        self.assertIn('id="todo-main"', body)
        self.assertNotIn("<!DOCTYPE html>", body)


class TodoCreateTests(TestCase):
    def test_create_adds_todo_and_returns_partial(self):
        resp = self.client.post(
            reverse("app:todo_create"), {"title": "Buy milk"}, **HTMX
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Todo.objects.count(), 1)
        self.assertContains(resp, "Buy milk")
        self.assertContains(resp, 'id="todo-main"')

    def test_blank_title_is_ignored(self):
        self.client.post(reverse("app:todo_create"), {"title": "   "}, **HTMX)
        self.assertEqual(Todo.objects.count(), 0)


class TodoToggleTests(TestCase):
    def test_toggle_flips_completed(self):
        todo = Todo.objects.create(title="Walk dog")
        self.client.post(reverse("app:todo_toggle", args=[todo.pk]), **HTMX)
        todo.refresh_from_db()
        self.assertTrue(todo.completed)
        self.client.post(reverse("app:todo_toggle", args=[todo.pk]), **HTMX)
        todo.refresh_from_db()
        self.assertFalse(todo.completed)


class TodoDeleteTests(TestCase):
    def test_delete_removes_todo(self):
        todo = Todo.objects.create(title="Temp")
        resp = self.client.delete(
            reverse("app:todo_delete", args=[todo.pk]), **HTMX
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Todo.objects.count(), 0)

    def test_get_not_allowed_on_delete(self):
        todo = Todo.objects.create(title="Temp")
        resp = self.client.get(reverse("app:todo_delete", args=[todo.pk]))
        self.assertEqual(resp.status_code, 405)


class TodoEditTests(TestCase):
    def test_edit_returns_edit_form(self):
        todo = Todo.objects.create(title="Old")
        resp = self.client.get(reverse("app:todo_edit", args=[todo.pk]), **HTMX)
        self.assertContains(resp, 'name="title"')
        self.assertContains(resp, 'value="Old"')

    def test_update_changes_title_and_returns_display_row(self):
        todo = Todo.objects.create(title="Old")
        resp = self.client.post(
            reverse("app:todo_update", args=[todo.pk]), {"title": "New"}, **HTMX
        )
        todo.refresh_from_db()
        self.assertEqual(todo.title, "New")
        self.assertContains(resp, "New")
        self.assertNotContains(resp, 'name="title"')  # back in display mode

    def test_row_returns_display_row(self):
        todo = Todo.objects.create(title="Cancelled edit")
        resp = self.client.get(reverse("app:todo_row", args=[todo.pk]), **HTMX)
        self.assertContains(resp, "Cancelled edit")
        self.assertNotContains(resp, 'name="title"')


class TodoFilterTests(TestCase):
    def setUp(self):
        self.active = Todo.objects.create(title="Active task")
        self.done = Todo.objects.create(title="Done task", completed=True)

    def test_active_filter_shows_only_incomplete(self):
        resp = self.client.get(reverse("app:todos") + "?filter=active", **HTMX)
        self.assertContains(resp, "Active task")
        self.assertNotContains(resp, "Done task")

    def test_completed_filter_shows_only_complete(self):
        resp = self.client.get(reverse("app:todos") + "?filter=completed", **HTMX)
        self.assertContains(resp, "Done task")
        self.assertNotContains(resp, "Active task")

    def test_remaining_count_reflects_incomplete(self):
        resp = self.client.get(reverse("app:todos"), **HTMX)
        self.assertContains(resp, "1 left")

    def test_invalid_filter_falls_back_to_all(self):
        resp = self.client.get(reverse("app:todos") + "?filter=bogus", **HTMX)
        self.assertContains(resp, "Active task")
        self.assertContains(resp, "Done task")
