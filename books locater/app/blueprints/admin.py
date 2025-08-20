from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from ..extensions import db
from ..models import Book, Shelf, BorrowRecord

bp = Blueprint("admin", __name__)


@bp.get("/")
@login_required
def dashboard():
	books = Book.query.order_by(Book.created_at.desc()).limit(20).all()
	shelves = Shelf.query.order_by(Shelf.floor, Shelf.track_number).all()
	records = BorrowRecord.query.order_by(BorrowRecord.borrowed_at.desc()).limit(50).all()
	return render_template("admin/dashboard.html", books=books, shelves=shelves, records=records)


@bp.post("/books")
@login_required
def create_book():
	title = request.form.get("title")
	author = request.form.get("author")
	genre = request.form.get("genre")
	isbn = request.form.get("isbn")
	description = request.form.get("description")
	floor = int(request.form.get("floor", 1))
	shelf_id = request.form.get("shelf_id")
	book = Book(title=title, author=author, genre=genre, isbn=isbn, description=description, floor=floor, shelf_id=shelf_id)
	db.session.add(book)
	db.session.commit()
	flash("Book created", "success")
	return redirect(url_for("admin.dashboard"))


@bp.get("/books/<int:book_id>/edit")
@login_required
def edit_book(book_id: int):
	book = Book.query.get_or_404(book_id)
	shelves = Shelf.query.order_by(Shelf.floor, Shelf.track_number).all()
	return render_template("admin/edit_book.html", book=book, shelves=shelves)


@bp.post("/books/<int:book_id>/edit")
@login_required
def update_book(book_id: int):
	book = Book.query.get_or_404(book_id)
	book.title = request.form.get("title")
	book.author = request.form.get("author")
	book.genre = request.form.get("genre")
	book.isbn = request.form.get("isbn")
	book.description = request.form.get("description")
	book.floor = int(request.form.get("floor", book.floor))
	shelf_id = request.form.get("shelf_id")
	book.shelf_id = int(shelf_id) if shelf_id else None
	book.is_available = bool(request.form.get("is_available"))
	db.session.commit()
	flash("Book updated", "success")
	return redirect(url_for("admin.dashboard"))


@bp.post("/books/<int:book_id>/delete")
@login_required
def delete_book(book_id: int):
	book = Book.query.get_or_404(book_id)
	db.session.delete(book)
	db.session.commit()
	flash("Book deleted", "info")
	return redirect(url_for("admin.dashboard"))


@bp.post("/books/<int:book_id>/toggle")
@login_required
def toggle_availability(book_id: int):
	book = Book.query.get_or_404(book_id)
	book.is_available = not book.is_available
	db.session.commit()
	flash("Book availability updated", "success")
	return redirect(url_for("admin.dashboard"))


@bp.post("/shelves")
@login_required
def create_shelf():
	floor = int(request.form.get("floor", 1))
	track_number = request.form.get("track_number")
	qr_slug = request.form.get("qr_slug")
	location_label = request.form.get("location_label")
	shelf = Shelf(floor=floor, track_number=track_number, qr_slug=qr_slug, location_label=location_label)
	db.session.add(shelf)
	db.session.commit()
	flash("Shelf created", "success")
	return redirect(url_for("admin.dashboard"))


@bp.post("/records/<int:record_id>/return")
@login_required
def mark_return(record_id: int):
	rec = BorrowRecord.query.get_or_404(record_id)
	if rec.returned_at is None:
		rec.returned_at = db.func.now()
		if rec.book:
			rec.book.is_available = True
		db.session.commit()
		flash("Marked as returned", "success")
	else:
		flash("Record already returned", "info")
	return redirect(url_for("admin.dashboard"))
