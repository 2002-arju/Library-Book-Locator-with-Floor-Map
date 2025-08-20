from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user
from werkzeug.security import check_password_hash
from ..models import Admin

bp = Blueprint("auth", __name__)


@bp.get("/login")
def login():
	return render_template("auth/login.html")


@bp.post("/login")
def login_post():
	email = request.form.get("email")
	password = request.form.get("password")
	admin = Admin.query.filter_by(email=email).first()
	if not admin or not check_password_hash(admin.password_hash, password):
		flash("Invalid credentials", "danger")
		return redirect(url_for("auth.login"))
	login_user(admin)
	flash("Welcome!", "success")
	return redirect(url_for("admin.dashboard"))


@bp.post("/logout")
def logout():
	logout_user()
	flash("Logged out", "info")
	return redirect(url_for("main.home"))
