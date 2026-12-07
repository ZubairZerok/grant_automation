import requests

url = "https://www.google.com"

response = requests.get(url)

print(response.status_code)
print(response.text[:500])