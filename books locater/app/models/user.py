from datetime import datetime
from flask_login import UserMixin
from ..extensions import db, login_manager
from .admin import Admin


class User(UserMixin, db.Model):
	__tablename__ = "users"

	id = db.Column(db.Integer, primary_key=True)
	email = db.Column(db.String(255), unique=True, nullable=False, index=True)
	password_hash = db.Column(db.String(255), nullable=False)
	name = db.Column(db.String(120), nullable=False)
	created_at = db.Column(db.DateTime, default=datetime.utcnow)

	def get_id(self):
		return str(self.id)


@login_manager.user_loader
def load_user(user_id):
	# Try Admin first, then User
	admin = Admin.query.get(int(user_id))
	if admin:
		return admin
	return User.query.get(int(user_id))
