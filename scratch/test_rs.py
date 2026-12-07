import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://rs.bau.edu.bd/pages/faculty", wait_until="networkidle")
        
        # Grab all links
        content = await page.evaluate('''() => {
            const links = Array.from(document.querySelectorAll('a')).map(a => a.href);
            return links.filter(l => l.includes('profile'));
        }''')
        
        print("Links:")
        print(content)
        
        text = await page.evaluate('''() => document.body.innerText.substring(0, 3000);''')
        print("Text:")
        print(text)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
