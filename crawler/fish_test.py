import requests
import json

url = "https://api.openalex.org/works?filter=primary_topic.id:https://openalex.org/T12319&per-page=1"

response = requests.get(url)

data = response.json()

paper = data["results"][0]

print(json.dumps(paper, indent=4))