import json

# =========================
# Reconstruct abstract
# =========================

def reconstruct_abstract(inverted_index):

    if not inverted_index:
        return ""

    words = []

    for word, positions in inverted_index.items():

        for pos in positions:
            words.append((pos, word))

    words.sort()

    return " ".join(word for pos, word in words)


# =========================
# Load raw data
# =========================

with open(
    "data/raw/fish_bau_436.json",
    "r",
    encoding="utf-8"
) as f:

    papers = json.load(f)


processed = []

# =========================
# Process every paper
# =========================

for paper in papers:

    # Authors
    authors = []

    for author_info in paper.get("authorships", []):

        author = author_info.get("author", {})

        name = author.get("display_name")

        if name:
            authors.append(name)

    # Journal
    primary_location = paper.get("primary_location") or {}
    source = primary_location.get("source") or {}
    journal = source.get("display_name", "")

    # Keywords
    keywords = []

    for keyword in paper.get(
        "keywords",
        []
    ):

        name = keyword.get(
            "display_name"
        )

        if name:
            keywords.append(name)

    # Abstract
    abstract = reconstruct_abstract(
        paper.get(
            "abstract_inverted_index"
        )
    )

    # Final record
    processed.append({

        "id":
            paper.get("id"),

        "title":
            paper.get("title"),

        "year":
            paper.get("publication_year"),

        "citations":
            paper.get("cited_by_count"),

        "doi":
            paper.get("doi"),

        "journal":
            journal,

        "authors":
            authors,

        "keywords":
            keywords,

        "abstract":
            abstract

    })


# =========================
# Save processed file
# =========================

with open(
    "data/processed/fish_processed.json",
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        processed,
        f,
        indent=4,
        ensure_ascii=False
    )

print(
    "Processed papers:",
    len(processed)
)