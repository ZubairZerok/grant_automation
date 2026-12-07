import asyncio
import httpx
from bs4 import BeautifulSoup
import re

async def main():
    ac = 'agron'
    url = f"https://{ac}.bau.edu.bd/pages/faculty"
    async with httpx.AsyncClient(verify=False) as client:
        resp = await client.get(url, timeout=30.0)
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        text = soup.get_text(separator='\n')
        
        blocks = text.split('View Profile')
        print(f"Split into {len(blocks)} blocks using 'View Profile'")
        if len(blocks) == 1:
            # Let's search case insensitive
            blocks = re.split(r'(?i)view profile', text)
            print(f"Case insensitive split: {len(blocks)}")
        
        if len(blocks) > 1:
            for block in blocks[:2]:
                lines = [l.strip() for l in block.split('\n') if l.strip()]
                print("LINES:", lines[-5:])
                
if __name__ == '__main__':
    asyncio.run(main())
