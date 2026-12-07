"""
Parse the faculty.html file from BAU to extract all teacher data.
"""
from bs4 import BeautifulSoup
import json
import re

with open('faculty.html', 'r', encoding='utf-8', errors='ignore') as f:
    html = f.read()

soup = BeautifulSoup(html, 'html.parser')

# Print sample of HTML structure
print("Sample HTML snippet:")
print(html[:3000])
