import base64
from io import BytesIO

import qrcode

from app.config import get_settings

settings = get_settings()


def pass_url(qr_token: str) -> str:
    return f"{settings.frontend_url.rstrip('/')}/pass/{qr_token}"


def qr_png_bytes(qr_token: str) -> bytes:
    img = qrcode.make(pass_url(qr_token))
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def qr_data_url(qr_token: str) -> str:
    encoded = base64.b64encode(qr_png_bytes(qr_token)).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def qr_image_url(qr_token: str) -> str:
    """Publicly fetchable URL for the QR PNG — email clients (Gmail etc.)
    strip data: URIs, so emails must reference an actual URL."""
    return f"{settings.backend_url.rstrip('/')}/api/bookings/pass/{qr_token}/qr.png"
