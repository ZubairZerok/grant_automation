import sqlite3
import json
from collections import Counter

conn = sqlite3.connect('database/bau_research.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Get all Research tool opportunities
query = """
SELECT co.id, co.type, co.idea, co.target_customers, co.revenue_model, co.tech_stack, co.feasibility, co.impact,
       GROUP_CONCAT(p.id, '|||') as paper_ids,
       GROUP_CONCAT(p.title, '|||') as paper_titles,
       GROUP_CONCAT(p.topic_slug, '|||') as topic_slugs,
       GROUP_CONCAT(t.name, '|||') as topic_names
FROM commercialization_opps co
LEFT JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
LEFT JOIN papers p ON cop.paper_id = p.id
LEFT JOIN topics t ON p.topic_slug = t.slug
WHERE co.type LIKE '%Research tool%'
GROUP BY co.id
"""

rows = cursor.execute(query).fetchall()
print(f"Total Research tool rows found: {len(rows)}")

# Let's inspect feasibility and impact distributions
feasibility_counts = Counter(r['feasibility'] for r in rows)
impact_counts = Counter(r['impact'] for r in rows)
print("\nFeasibility distribution:", dict(feasibility_counts))
print("Impact distribution:", dict(impact_counts))

# Let's inspect topic distributions
topics = []
for r in rows:
    if r['topic_names']:
        for tname in set(r['topic_names'].split('|||')):
            if tname:
                topics.append(tname)
topic_counts = Counter(topics)
print(f"\nTop 20 Topic names out of {len(topic_counts)} distinct topics:")
for tname, c in topic_counts.most_common(20):
    print(f"  {tname}: {c}")

# Let's check sample ideas
print("\nSample 10 ideas:")
for i, r in enumerate(rows[:10]):
    print(f"--- #{r['id']} [{r['feasibility']}/{r['impact']}] ---")
    print(f"Idea: {r['idea']}")
    print(f"Target: {r['target_customers']}")
    print(f"Revenue: {r['revenue_model']}")
    print(f"Tech: {r['tech_stack']}")
    print(f"Topics: {r['topic_names'][:100] if r['topic_names'] else 'None'}")
    print()
