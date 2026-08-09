import logging

import resend

from app.config import get_settings
from app.models import Booking
from app.services.qr import pass_url, qr_image_url

logger = logging.getLogger(__name__)
settings = get_settings()
resend.api_key = settings.resend_api_key


def send_booking_confirmation(booking: Booking) -> bool:
    if not settings.resend_api_key:
        logger.warning("RESEND_API_KEY not set — skipping confirmation email.")
        return False

    link = pass_url(booking.qr_token)
    qr_src = qr_image_url(booking.qr_token)
    wallet_html = ""
    if booking.wallet_initial and float(booking.wallet_initial) > 0:
        wallet_html = f"""
        <tr>
          <td style="padding:8px 0;color:#94A3B8;">Voucher balance</td>
          <td style="padding:8px 0;text-align:right;font-weight:600;">₦{booking.wallet_balance:,.0f}</td>
        </tr>
        """

    html = f"""
    <div style="background:#0F172A;padding:32px 16px;font-family:'Poppins',Arial,sans-serif;color:#F8FAFC;">
      <div style="max-width:480px;margin:0 auto;background:#1E293B;border-radius:16px;overflow:hidden;border:1px solid #334155;">
        <div style="padding:28px 28px 0;text-align:center;">
          <p style="text-transform:uppercase;letter-spacing:2px;color:#F59E0B;font-size:12px;font-weight:600;margin:0 0 8px;">{settings.event_name}</p>
          <h1 style="margin:0 0 4px;font-size:22px;">You're going! 🎟️</h1>
          <p style="color:#94A3B8;margin:0 0 24px;font-size:14px;">{settings.event_theme}</p>
        </div>
        <div style="padding:0 28px 24px;text-align:center;">
          <img src="{qr_src}" alt="QR code" width="180" height="180" style="background:#fff;border-radius:12px;padding:12px;" />
          <p style="color:#94A3B8;font-size:13px;margin-top:12px;">Show this QR code at Kohi Village stalls to redeem your voucher, and at entry check-in.</p>
        </div>
        <table style="width:100%;padding:0 28px 8px;border-collapse:collapse;">
          <tr>
            <td style="padding:8px 0;color:#94A3B8;">Booking ID</td>
            <td style="padding:8px 0;text-align:right;font-weight:600;">{booking.booking_ref}</td>
          </tr>
          <tr>
            <td style="padding:8px 0;color:#94A3B8;">Pass</td>
            <td style="padding:8px 0;text-align:right;font-weight:600;">{booking.pass_.name}</td>
          </tr>
          {wallet_html}
        </table>
        <div style="padding:8px 28px 28px;">
          <a href="{link}" style="display:block;text-align:center;background:#EA580C;color:#fff;text-decoration:none;padding:14px;border-radius:10px;font-weight:600;">View my pass</a>
        </div>
        <div style="padding:16px 28px 28px;border-top:1px solid #334155;color:#64748B;font-size:12px;text-align:center;">
          Hosted by Kohi Dojo &middot; Presented by LearnFactory &middot; Produced by NueLuks Studio
        </div>
      </div>
    </div>
    """

    try:
        resend.Emails.send({
            "from": settings.resend_from_email,
            "to": [booking.email],
            "subject": f"Your {booking.pass_.name} — {settings.event_name}",
            "html": html,
        })
        return True
    except Exception:
        logger.exception("Failed to send booking confirmation email for %s", booking.booking_ref)
        return False
