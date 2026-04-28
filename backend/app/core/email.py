"""Email service for sending OTP codes."""

import asyncio
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from .config import email_cfg

logger = logging.getLogger(__name__)


async def send_otp_email(to_email: str, otp: str) -> bool:
    ecfg = email_cfg()
    smtp_host = ecfg.get("smtp_host", "")
    smtp_port = ecfg.get("smtp_port", 587)
    smtp_user = ecfg.get("smtp_user", "")
    smtp_password = ecfg.get("smtp_password", "")
    from_email = ecfg.get("from_email", smtp_user)

    if not smtp_host or not smtp_user:
        logger.warning("Email not configured. OTP for %s: %s", to_email, otp)
        return True  # Return True in dev mode so flow continues

    msg = MIMEMultipart("alternative")
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = "M2M Trading Platform - Your OTP Code"

    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; padding: 20px;">
        <div style="max-width: 500px; margin: 0 auto; background: #1a1a2e; color: #fff;
                    border-radius: 10px; padding: 30px;">
            <h2 style="color: #e94560;">M2M Trading Platform</h2>
            <p>Your One-Time Password (OTP) is:</p>
            <div style="font-size: 32px; font-weight: bold; color: #0f3460;
                        background: #e6e6e6; padding: 15px; border-radius: 8px;
                        text-align: center; letter-spacing: 8px; margin: 20px 0;">
                {otp}
            </div>
            <p style="color: #aaa; font-size: 12px;">
                This OTP is valid for 5 minutes. Do not share it with anyone.
            </p>
        </div>
    </body>
    </html>
    """
    msg.attach(MIMEText(html, "html"))

    try:
        await aiosmtplib.send(
            msg,
            hostname=smtp_host,
            port=smtp_port,
            username=smtp_user,
            password=smtp_password,
            use_tls=ecfg.get("use_tls", True),
        )
        logger.info("OTP email sent to %s", to_email)
        return True
    except Exception as e:
        logger.error("Failed to send OTP email: %s", e)
        return False
