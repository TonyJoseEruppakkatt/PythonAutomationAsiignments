import os
import smtplib

from email.message import EmailMessage


def send_change_email(email_config, change):

    if not email_config.get("enabled", False):

        print("Email notification is disabled.")

        return

    password_variable = email_config.get(
        "sender_password_env",
        "WEBSITE_MONITOR_EMAIL_PASSWORD"
    )

    password = os.getenv(password_variable)

    sender = email_config.get("sender", "")
    receiver = email_config.get("receiver", "")

    if not password or not sender or not receiver:

        print("Email configuration is incomplete.")

        return

    message = EmailMessage()

    message["Subject"] = (
        f"Website Change Detected: {change['website']}"
    )

    message["From"] = sender
    message["To"] = receiver

    message.set_content(
        f"""
WEBSITE CHANGE ALERT

Website: {change['website']}

URL: {change['url']}

Detected At: {change['detected_at']}


OLD CONTENT:

{chr(10).join(change['old_content'])}


NEW CONTENT:

{chr(10).join(change['new_content'])}
"""
    )

    try:

        with smtplib.SMTP(
            email_config.get(
                "smtp_server",
                "smtp.gmail.com"
            ),
            int(email_config.get("smtp_port", 587))
        ) as server:

            server.starttls()

            server.login(
                sender,
                password
            )

            server.send_message(message)

        print("Email notification sent successfully.")

    except Exception as error:

        print("Email notification failed:", error)