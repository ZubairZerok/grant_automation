import json
import glob
import os

def count_papers():
    files = glob.glob('data/raw/**/*.json', recursive=True)
    seen = set()
    total = 0
    
    for f in files:
        if not os.path.isfile(f):
            continue
        try:
            with open(f, 'r', encoding='utf-8') as file:
                data = json.load(file)
                if isinstance(data, list):
                    for p in data:
                        paper_id = p.get('id', p.get('doi', str(p)))
                        seen.add(paper_id)
                        total += 1
                elif isinstance(data, dict):
                    # sometimes the data is inside 'results' or similar? Let's check
                    if 'results' in data and isinstance(data['results'], list):
                        for p in data['results']:
                            paper_id = p.get('id', p.get('doi', str(p)))
                            seen.add(paper_id)
                            total += 1
                    else:
                        print(f"File {f} is dict without 'results'. Keys: {list(data.keys())}")
        except Exception as e:
            print(f"Error loading {f}: {e}")
            
    print(f"Total raw items processed: {total}")
    print(f"Total unique raw papers: {len(seen)}")

if __name__ == '__main__':
    count_papers()
