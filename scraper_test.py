import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        print("Navigating to am.bau.edu.bd...")
        await page.goto("https://am.bau.edu.bd/pages/faculty", wait_until="networkidle")
        
        # Get the page text and try to find some names
        content = await page.content()
        with open("rendered_am.html", "w", encoding="utf-8") as f:
            f.write(content)
            
        # Try to find elements that look like faculty cards
        # E.g., we can look for headings or elements containing "Prof" or "Dr."
        names = await page.locator("h3, h4, h5, .card-title, .title, .name").all_text_contents()
        print("Found text in headings/names:")
        for name in set(names):
            if "Dr" in name or "Prof" in name or "Mst" in name:
                print(name.strip())
                
        await browser.close()

asyncio.run(main())
