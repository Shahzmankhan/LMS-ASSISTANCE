import json
from login import login

session = login()

with open('assignments.json', 'r', encoding='utf-8') as f:
    assignments = json.load(f)

if not assignments:
    raise SystemExit('No assignments found')

url = assignments[0]['url']
resp = session.get(url, timeout=15)
resp.raise_for_status()
with open('assignment_page.html', 'w', encoding='utf-8') as f:
    f.write(resp.text)
print('saved', url)
