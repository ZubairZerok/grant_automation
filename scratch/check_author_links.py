import sqlite3

conn = sqlite3.connect("database/bau_research.db")
c = conn.cursor()

print("Checking authors table sample:")
for r in c.execute("SELECT id, name, normalized_name, is_bau_faculty FROM authors WHERE is_bau_faculty = 1 LIMIT 20").fetchall():
    print(r)

print("\nChecking author_institutions:")
for r in c.execute("SELECT * FROM author_institutions LIMIT 10").fetchall():
    print(r)

print("\nChecking scholar_profiles:")
for r in c.execute("SELECT * FROM scholar_profiles LIMIT 5").fetchall():
    print(dict(zip([d[0] for d in c.description], r)))

conn.close()
