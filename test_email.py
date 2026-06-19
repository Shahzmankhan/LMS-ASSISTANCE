from emailer import send_email

test_data = [
    {
        "course": "Test Course",
        "assignment": "Automation Test Assignment",
        "due_date": "Tomorrow",
        "instructions": "This is a test.",
        "url": "https://example.com"
    }
]

send_email(test_data)