# Library Book Locator — Full Tutorial

This tutorial explains the what, why, and how of the project. It’s written as developer notes you can learn from and extend.

## 1) What you are building
- A modern library web app that lets users:
  - Search 10,000+ books by title, author, or genre
  - See the exact shelf location on an interactive SVG floor map
  - Follow a walking route (with animation) to the shelf; cross-floor via elevator
  - Scan shelf QR codes to view the shelf’s books
- Librarians get an admin panel to manage books, shelves, and returns.

## 2) Tech stack — what and why
- Backend: Flask (Python)
  - Simple, reliable, good ecosystem (Flask-Login, SQLAlchemy)
- ORM: SQLAlchemy
  - Write Python classes, get real SQL; portable across SQLite/MySQL
- Auth: Flask-Login (admin only)
  - Lightweight session management
- Database: SQLite by default; MySQL via `DATABASE_URL`
  - SQLite is zero-setup; MySQL is production-ready
- Frontend: Jinja2 templates + HTML/CSS/JS
  - Keeps UI snappy and simple to deploy
- Maps: SVG files + vanilla JS
  - Scalable vector, precise coordinates; DOM-friendly interactivity
- Routing: A* pathfinding on a derived walkable grid
  - Fast and deterministic; avoids shelf rectangles
- QR codes: `qrcode` + PNG generation
  - Prints and scanning are easy to integrate

## 3) Project structure
- `run.py`: App entry (runs the Flask dev server)
- `app/` package
  - `__init__.py`: App factory; registers blueprints & CLI (`init-db`, `seed`)
  - `config.py`: Reads env vars (`.env` supported via `python-dotenv`)
  - `extensions.py`: `db` (SQLAlchemy), `login_manager`
  - `models/`:
    - `Book`: metadata + shelf/floor + availability
    - `Shelf`: floor + rack id + QR slug + coordinates (`pos_x`, `pos_y`) for map markers
    - `User`: name/email for borrowers (simple records)
    - `Admin`: librarians (login)
    - `BorrowRecord`: links book → user/email, tracks return
  - `blueprints/`:
    - `main`: Home + Map pages
    - `search`: Search page
    - `api`: JSON API for books/shelves + borrow/return
    - `admin`: Dashboard + CRUD + mark returned + edit book
    - `auth`: Admin login/logout
    - `shelves`: Shelf pages + QR PNG
    - `users`: Simple user create endpoint (used by borrow flow)
  - `templates/`: Jinja2 pages (home, search, map, admin, auth, shelf)
  - `static/`: CSS, JS, SVG maps
  - `seed.py`: Adds admin, shelves (with coordinates), and 10k books

## 4) Database schema (concepts)
- Book
  - `title`, `author`, `genre`, `isbn`, `description`
  - `floor` (1..5), `shelf_id`, `is_available`
- Shelf
  - `floor`, `track_number` (rack id), `qr_slug`
  - `pos_x`, `pos_y` (0..100) → percentage coordinates in the SVG viewBox
- BorrowRecord
  - `book_id`, optional `user_id` (links to `User`) and/or `borrower_email`
  - `borrowed_at`, `returned_at`
- User
  - `name`, `email`
- Admin
  - `name`, `email`, `password_hash`

Why percentages for coordinates?
- SVG maps define a `viewBox`. Using 0..100 keeps coordinates consistent across different SVG sizes and viewports.

## 5) Building the backend
- App factory pattern:
  - Create and configure the app in `create_app()`
  - Initialize `db`, `login_manager`, register blueprints
  - Add Flask CLI commands for `init-db` and `seed`
- Blueprints → clean separation of concerns
  - `api` handles JSON; `admin` handles server-rendered HTML forms; `shelves` handles QR routes
- ORM models → keep logic in Python, migrations can be added later (e.g., Alembic)

## 6) Search & API
- `/api/books`: Filter by `q`, `genre`, `floor`; used by search page to render results
- `/api/books/<id>`: Returns extra details including shelf metadata
- `/api/books/<id>/borrow` + `/api/books/<id>/return`:
  - Update availability and record borrow/return
- `/api/users` (POST): Simple helper to create a user in the borrow flow

## 7) Frontend UI/UX
- Templates
  - `base.html`: Navbar + theme toggle + flash messages
  - `home.html`: Hero + feature cards + quick search
  - `search.html`: Search + results + map panel
  - `map.html`: Floor selector + SVG container
  - `admin/*.html`: Dashboard + edit book
- Styles (`static/css/styles.css`)
  - Responsive layout (grid), glassmorphism feel, focus states, animations
- Scripts
  - `main.js`: theme toggle + smooth scroll
  - `search.js`: fetches results; locate on map; Borrow/Return actions (prompts user name/email once and stores locally)
  - `map.js`: loads floor SVG, highlights shelf, computes and animates routes

## 8) Maps and routing
- Floor maps are `static/maps/floor{1..5}.svg`
- Shelf coordinates
  - Stored on `Shelf.pos_x/pos_y` (0..100) → we draw markers at these points
- Routing
  - Build a coarse walkable grid from the SVG by marking shelf rectangles as obstacles
  - Run A* between start and goal grid cells
  - Convert path cells to polyline points (percentages) and draw dashed route
  - Animate a small human icon along the polyline
- Cross-floor routing
  - Define elevator positions per floor
  - Route to elevator on the current floor → switch floor → route to destination shelf

Notes:
- A* is heuristic-based shortest path (here using Manhattan distance). On a coarse grid, it’s fast and simple.
- For production-level navigation, model real corridors/obstacles explicitly instead of auto-deriving from shelf rects.

## 9) Admin panel
- Recent Books → Edit / Toggle / Delete
- Add Book & Shelf forms
- Recent Activity
  - Shows borrower `user.name/email` (if linked) or fallback email
  - “Mark Returned” sets the book to Available and timestamps the record

## 10) Borrow/Return flow
- From search results:
  - Borrow: asks for your name/email once (stored in localStorage), creates/returns a user via `/api/users`, and calls `/api/books/<id>/borrow`
  - Return: calls `/api/books/<id>/return`
- Admin can also mark a record as returned in the dashboard

## 11) Seeding and real titles
- Default seed creates:
  - Admin user: `admin@example.com` / `admin123`
  - 5 floors × 50 shelves/floor (with coordinates)
  - 10,000 books (generated)
- Real book titles (optional): set `REAL_BOOKS=1` before seeding to fetch ~1000 titles from OpenLibrary subjects and mix them in

## 12) Configuration
- `.env` supported (via `python-dotenv`)
- Key env vars:
  - `SECRET_KEY`: Flask secret
  - `DATABASE_URL`: e.g., `mysql+pymysql://user:pass@host:3306/db`
  - `REAL_BOOKS=1`: include OpenLibrary titles on seed

## 13) Run, reset, and MySQL
- Run (PowerShell):
```powershell
python -m venv .venv
& .venv\Scripts\python.exe -m pip install -r requirements.txt
& .venv\Scripts\python.exe run.py
```
- Reset DB:
```powershell
Remove-Item .\instance\app.db -Force
& .venv\Scripts\python.exe -m flask --app run.py init-db
& .venv\Scripts\python.exe -m flask --app run.py seed
```
- Switch to MySQL:
```powershell
$env:DATABASE_URL = 'mysql+pymysql://user:pass@localhost:3306/library_locator'
& .venv\Scripts\python.exe -m flask --app run.py init-db
& .venv\Scripts\python.exe -m flask --app run.py seed
```

## 14) Deploying
- Use a Python host (Render/Fly/Heroku). Set env vars (`SECRET_KEY`, `DATABASE_URL`, optional `REAL_BOOKS`).
- Run with a production WSGI server (e.g., `gunicorn run:app`).
- Serve static files via Flask or a CDN proxy; cache SVGs aggressively.

## 15) How to extend
- Better routing: model hallways and elevator/stairs as a graph (nodes/edges), run A* on that graph rather than a coarse grid
- User accounts: add registration/login for readers (Flask-Login), save favorites/history
- Availability: integrate with an actual circulation system (due dates, holds)
- Maps: replace placeholders with real CAD-exported SVGs; tag zones with `data-*` attributes
- QR: add staff tools to print batches and track scans
- Search: add pagination and advanced filters (language, publication year)
- Migrations: add Alembic; avoid full resets in production

## 16) Glossary
- SVG: Scalable Vector Graphics; an XML format for vector images
- viewBox: Defines the logical coordinate system of an SVG; we map 0..100 to this space for convenience
- A* (A-star): A pathfinding algorithm using a heuristic to find shortest paths efficiently
- ORM: Object-Relational Mapping; maps Python classes to DB tables
- Blueprint: Flask’s way to organize groups of routes

---

You now know the architecture and decisions behind this project. Tweak floors, shelves, and maps; adjust routing resolution (`GRID_W`, `GRID_H`); and plug in a production database when ready.
