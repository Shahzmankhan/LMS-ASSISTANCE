import requests
from bs4 import BeautifulSoup

url = "https://lms.kiet.edu.pk/kietlms/login/index.php"
res = requests.get(url, timeout=15)
print("status", res.status_code)

soup = BeautifulSoup(res.text, "html.parser")
form = soup.find("form", id="login")
print("form", bool(form))

if form:
    for inp in form.find_all("input"):
        print("inp", inp.get("name"), inp.get("type"), inp.get("value"))
