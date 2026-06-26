from django.test import TestCase
from django.urls import reverse

HTMX = {"HTTP_HX_REQUEST": "true"}


class HomeTests(TestCase):
    def test_home_renders_at_root(self):
        resp = self.client.get(reverse("app:home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "<!DOCTYPE html>", html=False)
