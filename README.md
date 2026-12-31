# PulseNet — CodeAlpha Task 2: Social Media Platform

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Visit%20Site-6366f1?style=for-the-badge)](https://kishore63696.github.io/CodeAlpha_SocialMediaPlatform/)

### 🌐 Live Demo (Click to Visit)
**https://kishore63696.github.io/CodeAlpha_SocialMediaPlatform/**

> *Note: The Live Demo above is hosted via **GitHub Pages** (`docs/`) as an interactive frontend demo (using `localStorage` so anyone can test creating posts, image uploads, likes, comments, profiles, search, and the follow system instantly). The **full Python/Django + SQLite backend** source code is in the root of this repository.*

A mini full-stack social media web application built for the **CodeAlpha Full Stack Development Internship (Task 2)** using **Django (Python)**, **SQLite**, **HTML5**, **CSS3**, and **JavaScript**.

## Features
- **User Profiles** — Custom cover accent color, avatar upload, bio, location, website, verified badge, follower/following counts, and Posts / Liked Posts tabs.
- **Posts & Comments** — Create posts with text and optional image uploads, edit/delete your own posts, and submit/delete comments live via AJAX Fetch API.
- **Like & Follow System** — Instant AJAX like toggle with live counter, follow/unfollow toggle updating follower counts in real time, personalized **Following Feed** + **Explore Feed**, and **Who to Follow** suggestions.
- **Notifications** — Automatic alerts for likes, comments, and new followers with unread badge counter.
- **Search** — Search across users (name, username, bio) and post captions/hashtags.
- **REST JSON API** — `/api/posts/` returning feed data with like/comment counts.

## Quick Start

```bash
git clone https://github.com/<your-username>/CodeAlpha_SocialMediaPlatform.git
cd CodeAlpha_SocialMediaPlatform

python -m venv venv
venv\Scripts\activate   # Windows (use source venv/bin/activate on macOS/Linux)

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Visit **http://127.0.0.1:8000/**

### Demo Accounts
- `maya` / `demo1234`
- `alex` / `demo1234`
- `admin` / `admin123` (Django Admin at `/admin/`)

## Running Tests
```bash
python manage.py test
```
