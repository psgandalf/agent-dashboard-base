from django.shortcuts import render


def home(request):
    """The site's home page, served at '/'.

    Replace this placeholder with your app's primary page (e.g. its main list
    view) — keep it mounted at the root so the app opens on something useful.
    """
    return render(request, "pages/home.html")
