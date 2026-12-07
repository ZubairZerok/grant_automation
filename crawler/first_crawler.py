import requests
from bs4 import BeautifulSoup

url = input("Enter URL: ")

response = requests.get(url)

print("Status:", response.status_code)

soup = BeautifulSoup(response.text, "html.parser")

print("\nPAGE TITLE:")
print(soup.title.text if soup.title else "No title")

print("\nFIRST 10 LINKS:")

links = soup.find_all("a")

for link in links[:10]:
    print(link.get("href"))