from email.message import EmailMessage
import aiosmtplib
from relay.core.config import get_settings

import logging
logger = logging.getLogger(__name__)

async def send_verification_email(
        email: str,
        token: str
) -> None:
    settings = get_settings()

    verification_url = (
        f"{settings.frontend_url}/verify-email"
        f"?token={token}"
    )

    msg = EmailMessage()
    msg["From"] = (
         f"{settings.smtp_from_name} <{settings.smtp_from_email}>"
    )
    msg["To"] = email
    msg["Subject"] = "Verify your Relay email address"

    text_body = (
        f"Hi there,\n\n"
        f"Thanks for signing up for Relay!\n\n"
        f"Please verify your email address by clicking the link below:\n"
        f"{verification_url}\n\n"
        f"This link will expire in 30 minutes.\n\n"
        f"If you didn't create a Relay account, you can safely ignore this email.\n"
    )
    msg.set_content(text_body)

    html_body = f"""
    <!DOCTYPE html>
    <html>
      <body style="font-family: Arial, sans-serif; background-color: #f4f4f5; padding: 40px 0;">
        <table width="100%" cellpadding="0" cellspacing="0" style="max-width: 480px; margin: 0 auto; background: #ffffff; border-radius: 8px; padding: 32px;">
          <tr>
            <td>
              <h2 style="color: #18181b; margin-top: 0;">Verify your email address</h2>
              <p style="color: #52525b; line-height: 1.6;">
                Thanks for signing up for <strong>Relay</strong>! Click the button below to verify your email address.
              </p>
              <p style="text-align: center; margin: 32px 0;">
                <a href="{verification_url}"
                   style="background-color: #2563eb; color: #ffffff; padding: 12px 24px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">
                  Verify Email
                </a>
              </p>
              <p style="color: #71717a; font-size: 13px; line-height: 1.6;">
                Or copy and paste this link into your browser:<br />
                <a href="{verification_url}" style="color: #2563eb; word-break: break-all;">{verification_url}</a>
              </p>
              <p style="color: #a1a1aa; font-size: 12px; margin-bottom: 0;">
                This link will expire in 30 minutes. If you didn't create a Relay account, you can safely ignore this email.
              </p>
            </td>
          </tr>
        </table>
      </body>
    </html>
    """
    msg.add_alternative(html_body, subtype="html")

    smtp_kwargs = {
        "hostname": settings.smtp_host,
        "port": settings.smtp_port,
        "start_tls": False,
    }

    if settings.smtp_username and settings.smtp_password:
        smtp_kwargs["username"] = settings.smtp_username
        smtp_kwargs["password"] = settings.smtp_password

    try:
        await aiosmtplib.send(msg, **smtp_kwargs)
    except Exception:
        logger.exception("Failed to send verification email to %s", email)
