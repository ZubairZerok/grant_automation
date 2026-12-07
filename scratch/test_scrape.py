import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        print("Navigating to agronomy...")
        await page.goto("https://agron.bau.edu.bd/pages/faculty", wait_until="networkidle")
        await page.wait_for_timeout(2000)
        
        # Grab all text from the page to see how Email and Phone are formatted
        content = await page.evaluate('''() => {
            return document.body.innerText.substring(0, 3000);
        }''')
        
        print(content)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
