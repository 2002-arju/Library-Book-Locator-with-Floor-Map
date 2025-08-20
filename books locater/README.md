# Library Book Locator with Floor Map

Modern Flask app to search, locate, and manage 10,000+ library books across 5 floors with interactive SVG maps, cross-floor routing, QR shelves, and an admin panel.

## Features
- Search by title, author, genre with filters (floor + genre)
- Interactive SVG maps for 5 floors, animated marker and route
- Cross-floor routing via elevator nodes; walkable-path A* routing around shelves
- QR shelf pages and on-demand QR PNG
- Admin panel: add/edit/delete books, add shelves, toggle availability, mark returns, recent activity
- Borrow/Return: simple user creation (name/email) and borrowing from search
- SQLite by default; supports MySQL (`DATABASE_URL`)

## Quickstart (Windows PowerShell)
1) Create venv and install deps
```powershell
python -m venv .venv
& .venv\Scripts\python.exe -m pip install -r requirements.txt
```
2) Init DB and seed
```powershell
$env:FLASK_APP = "run.py"
& .venv\Scripts\python.exe -m flask --app run.py init-db
& .venv\Scripts\python.exe -m flask --app run.py seed
```
3) Run
```powershell
& .venv\Scripts\python.exe run.py
```
Open `http://localhost:5000`

## Admin
- Login: `http://localhost:5000/auth/login`
- Credentials: `admin@example.com` / `admin123`
- Dashboard: `http://localhost:5000/admin`
  - Add/edit/delete books, add shelves, toggle availability
  - Recent Activity with borrower name/email and "Mark Returned"

## Real Book Titles (optional)
Fetch ~1000 real titles from OpenLibrary on seed (requires internet):
```powershell
Remove-Item .\instance\app.db -Force
$env:REAL_BOOKS = '1'
& .venv\Scripts\python.exe -m flask --app run.py init-db
& .venv\Scripts\python.exe -m flask --app run.py seed
```

## Database
- Default: SQLite file at `instance/app.db`
- MySQL example:
```powershell
$env:DATABASE_URL = 'mysql+pymysql://user:pass@localhost:3306/library_locator'
```
Then run `flask init-db` (and `flask seed` as needed).

## Routing on the Map
- On the Map page, set your start point with "Set Start on Map", then "Show on Map" from search results
- If book is on a different floor, route goes to elevator, switches floors, and continues to shelf
- A* walkable grid is auto-derived from SVG shelf rectangles

## QR Shelves
- Create shelves in Admin; each shelf has a QR slug like `f1-r1`
- QR PNG: `/shelves/<slug>/qr.png`
- Shelf page: `/shelves/<slug>` lists books on that shelf

## Reset database (wipe and reseed)
```powershell
Remove-Item .\instance\app.db -Force
& .venv\Scripts\python.exe -m flask --app run.py init-db
& .venv\Scripts\python.exe -m flask --app run.py seed
```

## Project Structure
- `run.py`: app entry
- `app/`:
  - `__init__.py`: app factory + blueprints
  - `config.py`: settings (reads `.env`)
  - `extensions.py`: db, login manager
  - `models/`: `Book`, `Shelf`, `User`, `Admin`, `BorrowRecord`
  - `blueprints/`: `main`, `search`, `api`, `admin`, `auth`, `shelves`, `users`
  - `templates/`: Jinja2 pages (home, search, map, admin)
  - `static/`: css/js/maps (svg floor plans)
  - `seed.py`: seeding (shelves with positions, 10k books, admin)

## Deployment
- Frontend pages are server-rendered; deploy full Flask app
- Set environment variables: `SECRET_KEY`, `DATABASE_URL` (for MySQL), optionally `REAL_BOOKS=1`
- Services: Render/Fly/Heroku; use gunicorn for production
