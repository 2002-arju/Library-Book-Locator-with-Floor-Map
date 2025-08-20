import io
import qrcode


def generate_qr_png_bytes(url: str) -> bytes:
	qr = qrcode.QRCode(version=1, box_size=6, border=2)
	qr.add_data(url)
	qr.make(fit=True)
	img = qr.make_image(fill_color="black", back_color="white")
	buf = io.BytesIO()
	img.save(buf, format="PNG")
	return buf.getvalue()
