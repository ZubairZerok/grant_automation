import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Listen for all responses
        page.on("response", lambda response: print("<<", response.status, response.url))
        
        print("Navigating...")
        await page.goto("https://am.bau.edu.bd/pages/faculty", wait_until="networkidle", timeout=60000)
        
        # Wait a bit more just in case
        await page.wait_for_timeout(5000)
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
