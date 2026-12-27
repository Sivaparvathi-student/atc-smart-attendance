import os
import base64
import resend
from dotenv import load_dotenv

load_dotenv()

RESEND_API_KEY = os.getenv("RESEND_API_KEY")
MAIL_FROM = os.getenv("MAIL_FROM", "onboarding@resend.dev")
MAIL_FROM_NAME = os.getenv("MAIL_FROM_NAME", "ALIET Techpreneur Club")

resend.api_key = RESEND_API_KEY


def _safe_print(text: str):
    try:
        print(text, flush=True)
    except UnicodeEncodeError:
        try:
            print(text.encode("ascii", "replace").decode("ascii"), flush=True)
        except Exception:
            pass


def send_qr_email(
    to_email: str,
    student_name: str,
    event_name: str,
    qr_base64: str
) -> bool:
    if not RESEND_API_KEY:
        _safe_print("[EMAIL ERROR] Missing RESEND_API_KEY in environment")
        return False

    try:
        if "," in qr_base64:
            qr_base64 = qr_base64.split(",", 1)[1].strip()

        plain_body = (
            f"Hi {student_name},\n\n"
            f"You are registered for {event_name}.\n"
            f"Your secure entry pass QR code is attached as 'entry_pass_qr.png'.\n"
            f"Please show this QR code at the entrance.\n\n"
            f"ALIET Techpreneur Club\n"
        )

        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"></head>
<body style="font-family: Arial, sans-serif; background-color: #f4f4f5; margin: 0; padding: 20px;">
    <div style="max-width: 580px; margin: 0 auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; border-top: 6px solid #FFC107;">
        <div style="padding: 28px 24px;">
            <h2 style="color: #111; text-align: center;">Hi {student_name}, 👋</h2>
            <p style="color: #444; text-align: center;">
                You are registered for <strong>{event_name}</strong>.<br>
                Here is your <strong>secure QR entry pass</strong>:
            </p>
            <div style="text-align: center; margin: 25px auto; background: #fdfdfd; padding: 20px; border-radius: 12px; border: 2px dashed #FFC107; max-width: 300px;">
                <img src="cid:qrcode" alt="QR Code Entry Pass" width="240" height="240" style="display: block; margin: 0 auto;" />
                <p style="color: #777; font-size: 11px; margin: 10px 0 0 0;">(Can't see the image? Use the attached <b>entry_pass_qr.png</b>)</p>
            </div>
            <p style="color: #92400e; font-size: 13px; text-align: center;">
                📌 Show this QR code on your phone at the entrance. Do not share it with anyone.
            </p>
            <p style="color: #999; font-size: 12px; text-align: center;">
                ALIET Techpreneur Club © 2026
            </p>
        </div>
    </div>
</body>
</html>"""

        params = {
            "from": f"{MAIL_FROM_NAME} <{MAIL_FROM}>",
            "to": [to_email],
            "subject": f"Your Entry Pass for {event_name}",
            "html": html_body,
            "text": plain_body,
            "attachments": [
                {
                    "filename": "entry_pass_qr.png",
                    "content": qr_base64,
                }
            ],
        }

        response = resend.Emails.send(params)
        _safe_print(f"[EMAIL SUCCESS] QR Entry Pass sent to {to_email}: {response}")
        return True

    except Exception as e:
        _safe_print(f"[EMAIL ERROR] Failed to send email to {to_email}: {str(e)}")
        return False