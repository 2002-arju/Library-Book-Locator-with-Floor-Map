from datetime import datetime
from ..extensions import db


class BorrowRecord(db.Model):
	__tablename__ = "borrow_records"

	id = db.Column(db.Integer, primary_key=True)
	book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
	user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
	borrower_email = db.Column(db.String(255), nullable=True, index=True)
	borrowed_at = db.Column(db.DateTime, default=datetime.utcnow)
	returned_at = db.Column(db.DateTime, nullable=True)

	book = db.relationship("Book", back_populates="borrow_records")
	user = db.relationship("User", foreign_keys=[user_id])

	@property
	def is_returned(self) -> bool:
		return self.returned_at is not None
