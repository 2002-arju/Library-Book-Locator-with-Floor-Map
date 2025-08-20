from flask import Blueprint, request, jsonify, abort
from werkzeug.security import generate_password_hash
from ..extensions import db
from ..models import User

bp = Blueprint("users_api", __name__)


@bp.post("/api/users")
def create_user():
	d = request.get_json(force=True)
	email = (d.get("email") or "").strip().lower()
	name = (d.get("name") or "").strip()
	password = d.get("password") or ""
	if not email or not name:
		abort(400, "name and email required")
	user = User.query.filter_by(email=email).first()
	if user:
		return jsonify({"id": user.id, "email": user.email, "name": user.name})
	if not password:
		password = "password"
	user = User(email=email, name=name, password_hash=generate_password_hash(password))
	db.session.add(user)
	db.session.commit()
	return jsonify({"id": user.id, "email": user.email, "name": user.name}), 201
