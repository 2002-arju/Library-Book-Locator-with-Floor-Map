from flask import Blueprint, jsonify, request, abort
from sqlalchemy import or_
from ..extensions import db
from ..models import Book, Shelf, BorrowRecord, User

bp = Blueprint("api", __name__)


@bp.get("/books")
def api_books():
	query = request.args.get("q", "").strip()
	genre = request.args.get("genre")
	floor = request.args.get("floor")

	books_q = Book.query
	if query:
		like = f"%{query}%"
		books_q = books_q.filter(or_(Book.title.ilike(like), Book.author.ilike(like), Book.genre.ilike(like)))
	if genre:
		books_q = books_q.filter(Book.genre == genre)
	if floor:
		try:
			floor_num = int(floor)
		except ValueError:
			abort(400, "Invalid floor")
		books_q = books_q.filter(Book.floor == floor_num)

	books = [b.to_dict() for b in books_q.limit(100).all()]
	return jsonify({"items": books})


@bp.get("/books/<int:book_id>")
def api_book_detail(book_id: int):
	book = Book.query.get_or_404(book_id)
	data = book.to_dict()
	if book.shelf_id:
		shelf = Shelf.query.get(book.shelf_id)
		if shelf:
			data["shelf"] = shelf.to_dict()
	return jsonify(data)


@bp.post("/books")
def api_create_book():
	payload = request.get_json(force=True)
	book = Book(
		title=payload.get("title"),
		author=payload.get("author"),
		genre=payload.get("genre"),
		isbn=payload.get("isbn"),
		description=payload.get("description"),
		floor=int(payload.get("floor", 1)),
		shelf_id=payload.get("shelf_id"),
		is_available=bool(payload.get("is_available", True)),
	)
	db.session.add(book)
	db.session.commit()
	return jsonify(book.to_dict()), 201


@bp.patch("/books/<int:book_id>")
def api_update_book(book_id: int):
	payload = request.get_json(force=True)
	book = Book.query.get_or_404(book_id)
	for key in ["title", "author", "genre", "isbn", "description", "is_available"]:
		if key in payload:
			setattr(book, key, payload[key])
	if "floor" in payload:
		book.floor = int(payload["floor"]) if payload["floor"] is not None else book.floor
	if "shelf_id" in payload:
		book.shelf_id = payload["shelf_id"]
	db.session.commit()
	return jsonify(book.to_dict())


@bp.delete("/books/<int:book_id>")
def api_delete_book(book_id: int):
	book = Book.query.get_or_404(book_id)
	db.session.delete(book)
	db.session.commit()
	return jsonify({"status": "deleted"})


@bp.get("/shelves")
def api_shelves():
	shelves = Shelf.query.order_by(Shelf.floor, Shelf.track_number).all()
	return jsonify({"items": [s.to_dict() for s in shelves]})


@bp.post("/books/<int:book_id>/borrow")
def api_borrow(book_id: int):
	book = Book.query.get_or_404(book_id)
	if not book.is_available:
		abort(400, "Book already borrowed")
	payload = request.get_json(force=True)
	borrower = payload.get("borrower_email")
	user_id = payload.get("user_id")
	user = None
	if user_id is not None:
		user = User.query.get(user_id)
	rec = BorrowRecord(book_id=book.id, borrower_email=borrower, user_id=user.id if user else None)
	book.is_available = False
	db.session.add(rec)
	db.session.commit()
	return jsonify({"status":"borrowed", "record_id": rec.id})


@bp.post("/books/<int:book_id>/return")
def api_return(book_id: int):
	book = Book.query.get_or_404(book_id)
	if book.is_available:
		abort(400, "Book is not borrowed")
	rec = BorrowRecord.query.filter_by(book_id=book.id, returned_at=None).order_by(BorrowRecord.borrowed_at.desc()).first()
	if not rec:
		abort(400, "No active borrow record")
	rec.returned_at = db.func.now()
	book.is_available = True
	db.session.commit()
	return jsonify({"status":"returned"})
