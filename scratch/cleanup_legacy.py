import glob
import json
import os
import requests

def cleanup_legacy():
    intelligence_dir = "data/intelligence"
    files = glob.glob(os.path.join(intelligence_dir, "*_intelligence.json"))
    
    total_processed = 0
    total_valid = 0
    total_void = 0
    
    for filepath in files:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                papers = json.load(f)
                
            valid_papers = []
            void_ids = set()
            
            for paper in papers:
                total_processed += 1
                if "error" in paper or not paper.get("summary"):
                    total_void += 1
                    void_ids.add(paper.get("id"))
                else:
                    total_valid += 1
                    valid_papers.append(paper)
            
            # If there were void papers, we rewrite the intelligence JSON and log file
            if void_ids:
                # Rewrite intelligence
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(valid_papers, f, indent=2, ensure_ascii=False)
                
                # Rewrite log
                log_path = filepath.replace("_intelligence.json", "_intelligence_log.json")
                if os.path.exists(log_path):
                    with open(log_path, "r", encoding="utf-8") as f:
                        log_data = json.load(f)
                        
                    processed_ids = log_data.get("processed_ids", [])
                    new_processed = [pid for pid in processed_ids if pid not in void_ids]
                    
                    with open(log_path, "w", encoding="utf-8") as f:
                        json.dump({"processed_ids": sorted(new_processed)}, f, indent=2)
                        
        except Exception as e:
            print(f"Error reading {filepath}: {e}")

    print("=== LEGACY TOPIC ANALYSIS STATUS ===")
    print(f"Total Papers Claimed as Processed: {total_processed}")
    print(f"Actually Properly Analyzed: {total_valid}")
    print(f"Void/Blank Stubs Removed: {total_void}")

def test_api_key(api_key):
    print("\n=== TESTING GEMINI KEY ===")
    # Let's mock a paper
    paper = {
        "title": "Impact of climate change on fish breeding in Bangladesh",
        "summary": "",
        "methodology": "",
        "findings": []
    }
    
    # We will invoke the endpoint directly to see what it generates
    url = f"https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gemini-1.5-flash", 
        "messages": [
            {"role": "system", "content": "You are a research analyst. Extract findings and business ideas in JSON."},
            {"role": "user", "content": f"Please analyze this paper: {paper['title']}."}
        ]
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            print("API Key is WORKING. Received 200 OK.")
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            print(f"Sample response snippet (first 150 chars):\n{content[:150]}...")
        else:
            print(f"API Key TEST FAILED. Status: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    cleanup_legacy()
    test_api_key(os.environ.get("GEMINI_API_KEY", ""))
