from ..extensions import db


class Shelf(db.Model):
	__tablename__ = "shelves"

	id = db.Column(db.Integer, primary_key=True)
	floor = db.Column(db.Integer, nullable=False, index=True)
	track_number = db.Column(db.String(50), nullable=False, index=True)
	qr_slug = db.Column(db.String(120), unique=True, nullable=False)
	location_label = db.Column(db.String(120), nullable=True)
	pos_x = db.Column(db.Float, nullable=True)  # 0..100
	pos_y = db.Column(db.Float, nullable=True)  # 0..100

	books = db.relationship("Book", back_populates="shelf", cascade="all, delete-orphan")

	__table_args__ = (
		db.UniqueConstraint("floor", "track_number", name="uq_floor_track"),
	)

	def to_dict(self):
		return {
			"id": self.id,
			"floor": self.floor,
			"track_number": self.track_number,
			"qr_slug": self.qr_slug,
			"location_label": self.location_label,
			"pos_x": self.pos_x,
			"pos_y": self.pos_y,
		}
