from werkzeug.security import generate_password_hash
from flask import current_app
from .extensions import db
from .models import Admin, Shelf, Book
import os
import random

try:
	import requests  # type: ignore
except Exception:  # pragma: no cover
	requests = None


def fetch_real_books(limit: int = 1000):
	items = []
	if not requests:
		return items
	# Use OpenLibrary subjects to fetch popular books
	subjects = ["fiction","science","history","technology","art","philosophy","mathematics","biography","poetry","travel"]
	seen = set()
	for subj in subjects:
		if len(items) >= limit:
			break
		url = f"https://openlibrary.org/subjects/{subj}.json?limit=200"
		try:
			resp = requests.get(url, timeout=10)
			resp.raise_for_status()
			data = resp.json()
			for work in data.get("works", []):
				title = work.get("title")
				authors = work.get("authors") or []
				author = authors[0]["name"] if authors else "Unknown"
				key = (title, author)
				if title and key not in seen:
					seen.add(key)
					items.append({"title": title, "author": author, "genre": subj.title()})
					if len(items) >= limit:
						break
		except Exception:
			continue
	return items


def seed_data():
	admin_email = "admin@example.com"
	admin = Admin.query.filter_by(email=admin_email).first()
	if not admin:
		admin = Admin(email=admin_email, name="Admin", password_hash=generate_password_hash("admin123"))
		db.session.add(admin)

	# Create shelves per floor with positions (50 per floor: 10 columns x 5 rows)
	for floor in range(1, 6):
		cols, rows = 10, 5
		for idx in range(1, cols * rows + 1):
			col = (idx - 1) % cols
			row = (idx - 1) // cols
			x = 6 + col * ((100 - 12) / (cols - 1))
			y = 12 + row * ((60 - 24) / (rows - 1))
			slug = f"f{floor}-r{idx}"
			track = f"R{idx:02d}"
			if not Shelf.query.filter_by(qr_slug=slug).first():
				shelf = Shelf(
					floor=floor,
					track_number=track,
					qr_slug=slug,
					location_label=f"Floor {floor} · Rack {track}",
					pos_x=float(round(x, 2)),
					pos_y=float(round(y, 2)),
				)
				db.session.add(shelf)

	db.session.commit()

	# If books already exist, don't reseed books
	if Book.query.first():
		current_app.logger.info("Books already present; skipping generation")
		return

	real_books_flag = os.getenv("REAL_BOOKS", "0") == "1"
	real = fetch_real_books(1000) if real_books_flag else []

	adjectives = [
		"Hidden","Lost","Ancient","Modern","Silent","Brave","Curious","Golden","Crimson","Endless",
		"Forgotten","Secret","Distant","Sacred","Wandering","Celestial","Quantum","Digital","Feral","Eternal"
	]
	nouns = [
		"Library","Empire","Garden","Ocean","Chronicle","Journey","Archive","Algorithm","Canvas","Galaxy",
		"Mind","Machine","Forest","Spectrum","Odyssey","Blueprint","Paradox","Code","Symphony","Atlas"
	]
	topics = ["Fiction","Science","History","Technology","Art","Philosophy","Mathematics","Biography","Poetry","Travel"]
	auth_first = ["Ava","Liam","Noah","Emma","Olivia","Elijah","Mia","Sophia","Isabella","Lucas","Amir","Zara","Noor","Anya","Kai","Leo","Maya","Ivy","Aria","Nora"]
	auth_last = ["Smith","Johnson","Brown","Taylor","Anderson","Nguyen","Patel","Khan","Garcia","Martinez","Silva","Ivanov","Kim","Tanaka","Zhang","Singh","Ali","Hernandez","Kowalski","Novak"]

	def make_title(i: int) -> str:
		return f"{adjectives[i % len(adjectives)]} {nouns[(i//2) % len(nouns)]}: Volume {(i % 12) + 1}"

	def make_author(i: int) -> str:
		return f"{auth_first[i % len(auth_first)]} {auth_last[(i//3) % len(auth_last)]}"

	def pick_genre(i: int) -> str:
		return topics[i % len(topics)]

	floor_to_shelves = {f: Shelf.query.filter_by(floor=f).order_by(Shelf.id).all() for f in range(1, 6)}

	books_to_insert = []
	# Start with real books if present
	for i, rb in enumerate(real, start=1):
		floor = ((i - 1) % 5) + 1
		shelves = floor_to_shelves[floor]
		shelf = shelves[i % len(shelves)] if shelves else None
		books_to_insert.append(Book(
			title=rb["title"], author=rb["author"], genre=rb.get("genre") or pick_genre(i), floor=floor, shelf_id=shelf.id if shelf else None, description=f"Imported from OpenLibrary: {rb['title']}"
		))

	# Fill to 10,000 with generated ones
	total = 10000
	start_i = len(books_to_insert) + 1
	for i in range(start_i, total + 1):
		floor = ((i - 1) % 5) + 1
		shelves = floor_to_shelves[floor]
		shelf = shelves[i % len(shelves)] if shelves else None
		books_to_insert.append(Book(
			title=make_title(i),
			author=make_author(i),
			genre=pick_genre(i),
			floor=floor,
			shelf_id=shelf.id if shelf else None,
			isbn=f"ISBN-{i:05d}-{(i*7)%97:02d}",
			description=f"A compelling {pick_genre(i).lower()} work by {make_author(i)}.",
			is_available=True if i % 4 != 0 else False,
		))
		if len(books_to_insert) >= 1000:
			db.session.bulk_save_objects(books_to_insert)
			db.session.commit()
			books_to_insert.clear()

	if books_to_insert:
		db.session.bulk_save_objects(books_to_insert)
		db.session.commit()

	current_app.logger.info("Seed complete: created up to 10,000 books (including real titles if enabled)")
