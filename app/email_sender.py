import os
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

load_dotenv()

GMAIL_CLIENT_ID = os.getenv("GMAIL_CLIENT_ID")
GMAIL_CLIENT_SECRET = os.getenv("GMAIL_CLIENT_SECRET")
GMAIL_REFRESH_TOKEN = os.getenv("GMAIL_REFRESH_TOKEN")
GMAIL_SENDER = os.getenv("GMAIL_SENDER")
MAIL_FROM_NAME = os.getenv("MAIL_FROM_NAME", "ALIET Techpreneur Club")


def _safe_print(text: str):
    try:
        print(text, flush=True)
    except UnicodeEncodeError:
        try:
            print(text.encode("ascii", "replace").decode("ascii"), flush=True)
        except Exception:
            pass


def send_qr_email(to_email: str, student_name: str, event_name: str, qr_base64: str) -> bool:
    if not all([GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, GMAIL_REFRESH_TOKEN, GMAIL_SENDER]):
        _safe_print("[EMAIL ERROR] Missing Gmail API env variables")
        return False

    try:
        if "," in qr_base64:
            qr_base64 = qr_base64.split(",", 1)[1].strip()

        img_bytes = base64.b64decode(qr_base64)

        msg_root = MIMEMultipart("mixed")
        msg_root["Subject"] = f"Your Entry Pass for {event_name}"
        msg_root["From"] = f"{MAIL_FROM_NAME} <{GMAIL_SENDER}>"
        msg_root["To"] = to_email

        msg_related = MIMEMultipart("related")
        msg_root.attach(msg_related)

        msg_alt = MIMEMultipart("alternative")
        msg_related.attach(msg_alt)

        plain_body = (
            f"Hi {student_name},\n\n"
            f"You are registered for {event_name}.\n"
            f"Your secure entry pass QR code is attached as 'entry_pass_qr.png'.\n"
            f"Please show this QR code at the entrance.\n\n"
            f"ALIET Techpreneur Club\n"
        )
        msg_alt.attach(MIMEText(plain_body, "plain", "utf-8"))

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
        msg_alt.attach(MIMEText(html_body, "html", "utf-8"))

        inline_img = MIMEImage(img_bytes, "png")
        inline_img.add_header("Content-ID", "<qrcode>")
        inline_img.add_header("Content-Disposition", "inline")
        msg_related.attach(inline_img)

        attach_img = MIMEImage(img_bytes, "png")
        attach_img.add_header("Content-Disposition", "attachment", filename="entry_pass_qr.png")
        msg_root.attach(attach_img)

        creds = Credentials(
            token=None,
            refresh_token=GMAIL_REFRESH_TOKEN,
            client_id=GMAIL_CLIENT_ID,
            client_secret=GMAIL_CLIENT_SECRET,
            token_uri="https://oauth2.googleapis.com/token"
        )
        service = build("gmail", "v1", credentials=creds)

        raw_message = base64.urlsafe_b64encode(msg_root.as_bytes()).decode()
        service.users().messages().send(userId="me", body={"raw": raw_message}).execute()

        _safe_print(f"[EMAIL SUCCESS] QR Entry Pass sent to {to_email}")
        return True

    except Exception as e:
        _safe_print(f"[EMAIL ERROR] Failed to send email to {to_email}: {str(e)}")
        return False
