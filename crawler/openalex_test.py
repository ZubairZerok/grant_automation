import requests

url = "https://api.openalex.org/works?per-page=1"

response = requests.get(url)

data = response.json()

paper = data["results"][0]

print("TITLE:")
print(paper["title"])

print("\nYEAR:")
print(paper["publication_year"])

print("\nCITATIONS:")
print(paper["cited_by_count"])

print("\nDOI:")
print(paper["doi"])