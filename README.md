# 🐦 Network — Django Social Network

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Django](https://img.shields.io/badge/Django-6.1-green)
![JavaScript](https://img.shields.io/badge/JavaScript-Vanilla-yellow)
![Bootstrap](https://img.shields.io/badge/Bootstrap-4.4.1-purple)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey)

A Twitter-style social network built with Django and vanilla JavaScript, based on the CS50 Web (CS50W) Network project. Users can write short text posts, follow and unfollow each other, like posts, and edit their own posts inline — without a page reload.

> This is a learning project: a small, self-contained social feed, not a production social platform.

---

## ✨ Features

- **Authentication** — Register, log in, and log out with a custom Django user model. Registration checks that the two passwords match and that the username is not already taken, and logs the new user in automatically.
- **New post** — Signed-in users write a post from the compose box at the top of the All Posts page. Empty posts are ignored.
- **All Posts feed** — Every post in the network, newest first, with the author's name (linked to their profile), the post text, a timestamp, and a like count.
- **Pagination** — The All Posts feed shows 10 posts per page, with Previous/Next navigation and a "Page X of Y" indicator.
- **Profile pages** — Each user's profile shows their follower and following counts and all of their posts, newest first. Unknown usernames return a 404.
- **Follow / unfollow** — A button on another user's profile toggles following them. You cannot follow yourself, and anonymous visitors are sent to the login page first.
- **Following feed** — A dedicated page showing only posts by the people you follow, newest first.
- **Like / unlike** — Like or unlike any post on the All Posts feed. The count and the Like/Unlike label update in place via `fetch` — no page reload. Anonymous users get a JSON `403` ("Login required").
- **Edit your own posts** — The Edit button on your own posts swaps the text for a textarea in place; Save sends the new text to a JSON endpoint and swaps it back in. Only the author can edit a post (403 otherwise), and empty content is rejected (400).

There are **no comments, post deletion, search, avatars/bios, notifications, hashtags, or image uploads** in this project — see Limitations.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django (pinned in `requirements.txt`: Django 6.1.4) |
| Database | SQLite (`db.sqlite3`, created by migrations — not shipped with the repo) |
| Frontend | Django templates, Bootstrap 4.4.1 (CDN), vanilla JavaScript (`fetch` + JSON) — no framework, no build step |
| Dependencies | Django plus its dependencies only (`asgiref`, `sqlparse`, `tzdata`) — see `requirements.txt` |

> Note on versions: `requirements.txt` pins Django 6.1.4, the single migration was generated with Django 5.2.11, and `settings.py` is an older (Django 3.0-era) scaffold. The pinned `requirements.txt` is the source of truth for installing this project.

---

## 📁 Project Structure

```
Network/
├── manage.py
├── requirements.txt
├── project4/                  # Django project
│   ├── settings.py
│   ├── urls.py                # mounts the network app at the site root
│   ├── asgi.py
│   └── wsgi.py
└── network/                   # Django app
    ├── models.py              # User, Post
    ├── views.py
    ├── urls.py
    ├── admin.py               # scaffold only — no models registered
    ├── tests.py               # scaffold only — no tests yet
    ├── migrations/
    │   └── 0001_initial.py
    ├── static/network/
    │   ├── script.js          # like/unlike + inline edit (fetch/JSON)
    │   └── styles.css         # empty — all styling is Bootstrap
    └── templates/network/
        ├── layout.html
        ├── index.html         # All Posts + new post + pagination
        ├── following.html     # Following feed
        ├── profile.html       # profile, counts, follow button, posts
        ├── edit_post.html     # unused legacy template (editing is inline)
        ├── login.html
        └── register.html
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3
- pip

### Installation

```bash
git clone https://github.com/negin-srv/Network.git
cd Network

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

python manage.py migrate
python manage.py runserver
```

Then open http://127.0.0.1:8000/ in your browser and register an account.

There is no seed data or demo account: a fresh install starts empty, with a "No posts yet." feed. Register a second account (for example in a private/incognito window) to try following, the Following feed, and liking each other's posts.

Optional: `python manage.py createsuperuser` gives you access to Django admin at `/admin/` — note that this app registers no models there, so it only shows Django's built-in Users and Groups.

---

## 📖 Usage

1. **Register** an account (or log in).
2. Write a **new post** in the compose box on the All Posts page.
3. Browse **All Posts** — 10 per page, newest first — and use Previous/Next to page through them.
4. Click any username to open their **profile**: see their follower/following counts and their posts.
5. **Follow** them from their profile, then open the **Following** page to see a feed of only the people you follow.
6. **Like** a post (and click again to unlike) — the count updates instantly.
7. On your own posts, click **Edit**, change the text inline, and **Save**.

---

## 🗃️ Data Models

All models live in `network/models.py` — there are only two.

### `User` (extends `AbstractUser`)

| Field | Type | Notes |
|---|---|---|
| `following` | ManyToMany → `self` | `symmetrical=False`, `blank=True`; the reverse relation is `followers` |

So `user.following` is everyone that user follows, and `user.followers` is everyone following them — follower/following counts on a profile are just the sizes of these two sets. All other fields are Django's built-in user fields.

### `Post`

| Field | Type | Notes |
|---|---|---|
| `author` | ForeignKey → `User` | `on_delete=CASCADE`, `related_name="posts"` |
| `content` | TextField | The post text |
| `likes` | ManyToMany → `User` | `blank=True`, `related_name="liked_posts"` — the like count is the size of this set |
| `created_at` | DateTimeField | `auto_now_add=True` |

`Post.__str__` returns `"<author> - <first 30 characters of content>"`.

---

## 🛣️ Routes & JSON Endpoints

| Route | View | Description |
|---|---|---|
| `""` | `index` | All Posts feed (GET) and create a post (POST); paginated, 10 per page |
| `login` / `logout` / `register` | `login_view` / `logout_view` / `register` | Authentication |
| `profile/<username>` | `profile` | A user's profile and posts; 404 for unknown users |
| `follow/<username>` | `follow` | Follow/unfollow toggle (POST), redirects back to the profile |
| `following` | `following` | Feed of posts by users you follow (login required) |
| `like/<post_id>` | `like` | JSON like/unlike toggle |
| `edit/<post_id>` | `edit_post` | JSON get/edit a post's content |
| `admin/` | Django admin | Built-in Users/Groups only |

The two JSON endpoints are what `static/network/script.js` talks to:

**Like** — `POST /like/<post_id>` (any method is accepted by the view)

```json
{ "likes": 3, "is_liked": true }
```

Anonymous requests return `403` with `{ "error": "Login required" }`.

**Edit** — `GET /edit/<post_id>` returns the current text, `POST /edit/<post_id>` saves new text:

```json
{ "content": "the post text" }
```

Only the author may edit: other users get `403` with `{ "error": "Not allowed" }`, and empty content gets `400` with `{ "error": "Content cannot be empty" }`.

---

## ⚠️ Configuration & Security Notes

This project ships with development settings. Before deploying anywhere public:

- `DEBUG = True` is set in `project4/settings.py` — turn it off for production.
- `SECRET_KEY` is hardcoded in `settings.py` — rotate it and load it from an environment variable instead.
- `ALLOWED_HOSTS = []` is empty — set it for your deployment host.

---

## 🚧 Limitations & Roadmap

Current limitations, as implemented:

- No comments, no post deletion, no search, no bios/avatars, no notifications, no hashtags, and no image uploads.
- Pagination exists only on the All Posts feed; profile pages and the Following feed load all of their posts at once.
- Like buttons appear only on the All Posts feed, not on profile or Following pages.
- No tests yet (`tests.py` is the untouched Django scaffold), and no LICENSE.
- Access control is done with manual `is_authenticated` checks rather than `@login_required`; `styles.css` is empty, so all styling comes from the Bootstrap CDN.

Roadmap ideas:

- [ ] Add tests
- [ ] Add pagination to profile and Following feeds
- [ ] Add like/edit controls to profile and Following pages
- [ ] Add comments and post deletion
- [ ] Move `SECRET_KEY` to an environment variable and add production settings

---

## 🙏 Acknowledgements

Based on the Network project from Harvard's [CS50 Web Programming with Python and JavaScript](https://cs50.harvard.edu/web/) (CS50W).

## 👤 Author

GitHub: [@negin-srv](https://github.com/negin-srv)
