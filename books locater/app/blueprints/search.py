from flask import Blueprint, render_template, request

bp = Blueprint("search", __name__)


@bp.get("/")
def search_page():
	query = request.args.get("q", "")
	return render_template("search.html", q=query)
