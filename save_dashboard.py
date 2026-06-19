from login import login

session = login()
resp = session.get('https://lms.kiet.edu.pk/kietlms/my/Student_Portal.php', timeout=15)
resp.raise_for_status()
with open('dashboard.html', 'w', encoding='utf-8') as f:
    f.write(resp.text)
print('dashboard saved', len(resp.text))
