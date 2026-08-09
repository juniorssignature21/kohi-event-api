import base64
from io import BytesIO

import qrcode

from app.config import get_settings

settings = get_settings()


def pass_url(qr_token: str) -> str:
    return f"{settings.frontend_url.rstrip('/')}/pass/{qr_token}"


def qr_data_url(qr_token: str) -> str:
    img = qrcode.make(pass_url(qr_token))
    buf = BytesIO()
    img.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"
