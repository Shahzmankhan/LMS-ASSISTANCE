# notifier.py
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import config
import json
from datetime import datetime, timedelta


def send_email(subject, body):
    """Send an email using Gmail SMTP."""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = config.EMAIL_SENDER
        msg['To'] = config.EMAIL_RECEIVER
        msg['Subject'] = subject

        # Add body
        msg.attach(MIMEText(body, 'plain'))

        # Connect to Gmail SMTP
        server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
        server.starttls()  # Secure the connection
        server.login(config.EMAIL_SENDER, config.EMAIL_PASSWORD)
        text = msg.as_string()
        server.sendmail(config.EMAIL_SENDER, config.EMAIL_RECEIVER, text)
        server.quit()

        print(f"[OK] Email sent to {config.EMAIL_RECEIVER}")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")
        return False


def _parse_due_date(due_date_str):
    """Try to extract a datetime object from a due-date string."""
    if not due_date_str or 'no due date' in due_date_str.lower():
        return None

    text = due_date_str.strip()
    # Remove common prefixes
    text = re.sub(r'^(due\s*date\s*[:\-]?|due\s*[:\-]?)', '', text, flags=re.I).strip()
    # Use first line only
    text = text.splitlines()[0].strip()

    candidates = [
        '%A, %d %B %Y, %I:%M %p',
        '%A, %d %B %Y, %H:%M',
        '%d %B %Y, %I:%M %p',
        '%d %B %Y, %H:%M',
        '%B %d, %Y, %I:%M %p',
        '%B %d, %Y, %H:%M',
        '%d %B %Y',
        '%B %d, %Y',
        '%Y-%m-%d %H:%M',
        '%Y-%m-%d',
    ]

    for fmt in candidates:
        try:
            return datetime.strptime(text, fmt)
        except Exception:
            continue

    # Fallback: extract a date-like substring and try again
    m = re.search(r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text)
    if m:
        try:
            return datetime.strptime(m.group(1), '%d %B %Y')
        except Exception:
            pass

    return None


def check_due_assignments():
    """Check assignments.json for assignments due soon and send reminders."""
    try:
        with open('assignments.json', 'r', encoding='utf-8') as f:
            assignments = json.load(f)

        if not assignments:
            print("No assignments to check.")
            return

        today = datetime.now().date()
        reminders = []

        for assignment in assignments:
            due_date_str = assignment.get('due_date', '')
            # Parse due date
            due_date_dt = _parse_due_date(due_date_str)
            if due_date_dt is None:
                continue

            due_date_date = due_date_dt.date()
            days_until_due = (due_date_date - today).days

            submitted = assignment.get('submitted')
            status_text = assignment.get('submission_status', 'Unknown')

            # Determine if we should remind
            reminder_type = None
            if submitted is False:
                if days_until_due < 0:
                    reminder_type = 'overdue'
                elif days_until_due <= 3:
                    reminder_type = 'due_soon'
            elif submitted is None:
                # Unknown submission status: be conservative and remind if due soon or overdue
                if days_until_due <= 3:
                    reminder_type = 'due_soon' if days_until_due >= 0 else 'overdue'

            if reminder_type:
                reminders.append({
                    'course': assignment.get('course'),
                    'assignment': assignment.get('assignment'),
                    'due_date': due_date_str,
                    'days_left': days_until_due,
                    'status': status_text,
                    'reminder_type': reminder_type,
                    'url': assignment.get('url'),
                })

        if reminders:
            body = "Assignments needing attention:\n\n"
            for item in reminders:
                body += f"Course: {item['course']}\n"
                body += f"Assignment: {item['assignment']}\n"
                body += f"Due: {item['due_date']}\n"
                body += f"Days left: {item['days_left']}\n"
                body += f"Status: {item['status']}\n"
                body += f"URL: {item['url']}\n"
                body += f"Type: {item['reminder_type']}\n"
                body += "-"*60 + "\n"

            subject = f"LMS Reminder: {len(reminders)} assignment(s) need attention"
            send_email(subject, body)
        else:
            print("No assignments need attention (all submitted or no due dates).")

    except FileNotFoundError:
        print("assignments.json not found. Run the scraper first.")
    except Exception as e:
        print(f"Error checking assignments: {e}")


if __name__ == "__main__":
    check_due_assignments()
