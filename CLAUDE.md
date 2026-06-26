# CLAUDE.md

Standing instructions for an agent (or developer) implementing features in this repository. Read this before writing code.

## What this is

A **green-by-default Django web app** built on the [labb](https://labb.io) UI stack. You will be given a task describing a feature to add. Your job: implement it cleanly and **leave the test suite green**. Keep changes minimal and idiomatic — match the existing code rather than introducing new patterns or dependencies.

## Definition of done (non-negotiable)

A change is finished only when all three succeed from the project root:

```bash
uv run python manage.py makemigrations   # generate migrations for any model change
uv run python manage.py migrate          # applies cleanly
uv run python manage.py test             # ALL tests pass
```

Write tests for what you add (mirror `app/tests.py`). A green suite is the signal that you are done — not your own say-so. The repo starts green, so any failure after your work is yours to fix.

## Stack

- **Django 6.0**, **Python 3.12+**. Dependencies are managed by **`uv`** (`pyproject.toml` + `uv.lock`) — never pip or poetry. Add a dependency with `uv add <pkg>`; run anything with `uv run <cmd>`.
- **SQLite** (`db.sqlite3`) — zero-config, local, no external services.
- **Frontend:** Tailwind CSS 4 + DaisyUI 5 (compiled to `static/css/output.css`), **django-cotton** components, the **labbui** component library (`<c-lb.*>`) and **labbicons** (`<c-lbi.*>`), **htmx** for server-driven interactivity (Alpine.js is available for small client-side touches).

## Layout

```
app/
  models.py  views.py  urls.py  tests.py
  templates/pages/      full pages + _partial.html fragments (htmx swaps target these)
  templates/cotton/     reusable cotton components (invoked as <c-name/>)
  static/
config/        settings.py (SQLite), urls.py, wsgi.py
manage.py  pyproject.toml  uv.lock
```

`INSTALLED_APPS` already includes `labb`, `labbicons`, `django_cotton`, `app`, `django_htmx`. The app uses `app_name = "app"`, so reference URLs as `{% url 'app:name' %}`. The `django_htmx` middleware is installed, so `request.htmx` is available in views.

## Conventions

The **Todo demo is the reference implementation** — read `app/views.py`, `app/templates/pages/todos.html` (+ its `_todo_*.html` partials), and `app/tests.py` before writing anything, and follow their shape.

- **Models** — plain `models.Model`; give each a `Meta.ordering` and a `__str__`. Generate the migration in the same change.
- **Views & URLs** — function-based views. The htmx pattern: a view returns the **full page** on a normal request and just the **swapped partial** when `request.htmx` is true; mutating views (POST/DELETE) return the updated region's partial. Restrict methods with `@require_http_methods`.
- **Serve the primary page at the site root (`/`).** The project ships a placeholder `home` view there — replace it with your app's main page (usually the list view) so the app opens on something useful. Mount secondary routes beneath it; do **not** leave the app on a sub-path with an empty root.
- **Templates**
  - Wrap every page in the base layout: `<c-layouts.base title="…"> … </c-layouts.base>`.
  - Build UI from labbui components: `<c-lb.card>`, `<c-lb.button variant="primary" icon="rmx.add">`, `<c-lb.input>`, `<c-lb.badge>`, `<c-lb.join>`, … Icons are the Remix set: `<c-lbi.rmx.NAME />` (or `<c-lbi n="rmx.NAME" />` for a dynamic name).
  - Custom components live in `templates/cotton/` and are invoked `<c-filename/>` (hyphens in the tag map to underscores in the filename, e.g. `<c-status-badge/>` → `cotton/status_badge.html`).
  - Style with Tailwind 4 + DaisyUI classes already used elsewhere (`bg-base-100`, `text-base-content/70`, `badge-success`, `table`, `rounded-xl`, …).
  - **htmx:** forms/buttons use `hx-get`/`hx-post`/`hx-delete` with `hx-target` + `hx-swap="outerHTML"`; give each swappable region a stable `id`. CSRF is carried by the body's `hx-headers`, so htmx requests need no `{% csrf_token %}`.
- **Tests** — Django `TestCase` + `reverse()`. For htmx endpoints pass `**{"HTTP_HX_REQUEST": "true"}`. Assert status code, response content, and DB state. Mirror `app/tests.py`.

## Learn the component library — don't guess

Ask the tooling instead of inventing a labbui component's API:

```bash
uv run labb llms                       # labb's llms.txt: component usage written for AI
uv run labb components ex --tree       # browse every component with examples
uv run labb components inspect <name>  # one component's props and usage
```

## Gotchas

- **Migrations are part of the change.** Editing a model without `makemigrations` leaves the test DB out of sync and the suite red. Always generate (and keep) the migration file.
- **CSS is compiled for you — use any class.** The build pipeline runs `labb build` (`npx @tailwindcss/cli`) after you finish, so any Tailwind/DaisyUI class you write into templates is compiled into `static/css/output.css`. You do **not** need to run a CSS build yourself, and you need not restrict yourself to classes already present. Don't hand-edit `output.css` (it's generated).
- **Style via the DaisyUI theme.** To match a chosen design's colours, set the theme tokens (`--color-primary`, `--color-secondary`, `--color-accent`, their `-content` variants, and the `--color-base-*` neutrals) in `static_src/input.css` rather than hardcoding hex values throughout the templates. Keep `bg-primary` / `btn-primary` etc. in the markup and let the theme carry the palette.
- **Alpine.js is loaded for you.** The base layout force-loads Alpine (`<c-lb.m.dependencies alpine>`), so raw `x-data` / `@keydown` / `@click` directives work out of the box — do NOT add Alpine via a separate CDN `<script>`. labb is otherwise zero-JS and only auto-loads Alpine for its `.x` reactive components (`<c-lb.button.x>` etc.). If interactivity silently does nothing, it is almost never a labb/htmx bug — check that your handler is actually firing.
- **Stay green and minimal.** Don't refactor unrelated code beyond the task. Implement the task, match the surrounding conventions, keep the suite passing.
