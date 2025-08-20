from datetime import datetime
from sqlalchemy import Index
from ..extensions import db


class Book(db.Model):
	__tablename__ = "books"

	id = db.Column(db.Integer, primary_key=True)
	title = db.Column(db.String(255), nullable=False, index=True)
	author = db.Column(db.String(255), nullable=False, index=True)
	genre = db.Column(db.String(100), nullable=True, index=True)
	isbn = db.Column(db.String(20), unique=True, nullable=True)
	description = db.Column(db.Text, nullable=True)

	floor = db.Column(db.Integer, nullable=False, default=1)
	shelf_id = db.Column(db.Integer, db.ForeignKey("shelves.id"), nullable=True)

	is_available = db.Column(db.Boolean, default=True, nullable=False)
	created_at = db.Column(db.DateTime, default=datetime.utcnow)
	updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

	shelf = db.relationship("Shelf", back_populates="books")
	borrow_records = db.relationship("BorrowRecord", back_populates="book", cascade="all, delete-orphan")

	__table_args__ = (
		Index("ix_books_search", "title", "author", "genre"),
	)

	def to_dict(self):
		return {
			"id": self.id,
			"title": self.title,
			"author": self.author,
			"genre": self.genre,
			"isbn": self.isbn,
			"description": self.description,
			"floor": self.floor,
			"shelf_id": self.shelf_id,
			"is_available": self.is_available,
		}
