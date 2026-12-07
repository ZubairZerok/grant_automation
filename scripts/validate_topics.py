from engine.topics import TOPICS, all_slugs
slugs = all_slugs()
print(f'Total topics: {len(slugs)}')
new_ones = [t for t in TOPICS if t['slug'] in ('rice_cultivation', 'agri_systems', 'agri_science_fert')]
for t in new_ones:
    print(f'  Added: {t["slug"]} -> {t["name"]} ({t["group"]})')
print("Parse OK!")
