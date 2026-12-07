import time
import subprocess
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

def main():
    print("Starting live sync daemon...")
    while True:
        print("Running database migration to sync live intelligence...")
        try:
            # We run without --reset so it incrementally updates the existing database
            subprocess.run(["python", "database/migrate.py"], cwd=ROOT, check=True)
            print("Sync complete. Waiting 60 seconds...")
        except subprocess.CalledProcessError as e:
            print(f"Error during migration sync: {e}")
            
        time.sleep(60)

if __name__ == "__main__":
    main()
