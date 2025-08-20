from flask import Blueprint, render_template, abort, Response, request, url_for
from ..models import Shelf
from ..utils.qrcodes import generate_qr_png_bytes

bp = Blueprint("shelves", __name__)


@bp.get("/<string:qr_slug>")
def shelf_by_qr(qr_slug: str):
	shelf = Shelf.query.filter_by(qr_slug=qr_slug).first()
	if not shelf:
		abort(404)
	return render_template("shelf.html", shelf=shelf)


@bp.get("/<string:qr_slug>/qr.png")
def shelf_qr_png(qr_slug: str):
	shelf = Shelf.query.filter_by(qr_slug=qr_slug).first()
	if not shelf:
		abort(404)
	url = request.url_root.rstrip('/') + url_for('shelves.shelf_by_qr', qr_slug=qr_slug)
	png = generate_qr_png_bytes(url)
	return Response(png, mimetype='image/png')
