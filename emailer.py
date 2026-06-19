import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import config


def send_email(assignments):

    if not assignments:
        print("No assignments to email.")
        return

    body = "Upcoming LMS Assignments:\n\n"

    for a in assignments:
        body += f"""
Course: {a['course']}
Assignment: {a['assignment']}
Due Date: {a['due_date']}
URL: {a['url']}

--------------------------------
"""

    msg = MIMEMultipart()
    msg["From"] = config.EMAIL_SENDER
    msg["To"] = config.EMAIL_RECEIVER
    msg["Subject"] = "LMS Assignment Reminder"

    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
        server.starttls()
        server.login(config.EMAIL_SENDER, config.EMAIL_PASSWORD)

        server.send_message(msg)
        server.quit()

        print("Email sent successfully!")

    except Exception as e:
        print("Email sending failed:", e)