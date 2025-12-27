# Copilot Instructions for vibra-music-app

## Project Overview
- **vibra-music-app** is a Flask-based web application for music playback, playlist, and album management.
- The backend is in `app.py` and uses SQLite (`vibra.db`) for persistent storage.
- Frontend uses HTML templates (Jinja2), static JS/CSS, and audio files.

## Key Components
- **Backend:**
  - `app.py`: All Flask routes, DB schema, user authentication (Flask-Login), and API endpoints.
  - Database tables: `user`, `playlist`, `track`, `album`, `album_track`.
  - API endpoints for playlist and track management (see `/api/*` routes in `app.py`).
- **Frontend:**
  - `templates/`: Jinja2 HTML templates for all pages (login, index, albums, playlists, search, tracklist).
  - `static/js/main.js`: Music player UI logic (play/pause, volume, card effects).
  - `static/js/auth.js`: Handles login/signup tab switching, form validation, and localStorage for demo auth.
  - `static/css/style.css`: Main styles.
  - `static/audio/`: Music files.

## Developer Workflows
- **Run locally:**
  - Start with `python app.py` (auto-creates DB/tables/sample data if missing).
  - Debug mode is enabled by default.
- **DB Reset:**
  - Delete `vibra.db` and restart app to reinitialize schema/sample data.
- **No formal test suite**; manual browser testing is standard.

## Project Conventions
- All Flask routes and logic are in a single `app.py` file.
- Jinja2 templates are named to match their route (e.g., `albums.html` for `/albums`).
- JS/CSS is organized by feature (auth, player, etc.) in `static/js` and `static/css`.
- User authentication uses Flask-Login, but some demo logic in `auth.js` uses localStorage for UI only.
- API endpoints return JSON or XML (for `/api/search?format=xml`).

## Integration Points
- No external APIs; all data is local (SQLite, static files).
- Uses Flask-WTF and WTForms for form validation.
- JS fetches and updates data via `/api/*` endpoints.

## Examples
- To add a new page: create a template in `templates/`, add a route in `app.py`, and link it in the UI.
- To add a new DB field: update schema in `app.py`, delete `vibra.db`, restart app.

---
For questions, review `app.py` for backend logic and `static/js/` for UI behavior. Keep new code consistent with these patterns.
