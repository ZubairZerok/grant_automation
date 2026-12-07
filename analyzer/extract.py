import fitz

pdf = fitz.open("papers/ft_1.pdf")

text = ""

for page in pdf:
    text += page.get_text()

print(text[:5000])