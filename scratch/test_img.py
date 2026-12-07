import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        # Let's check RS (Layout A)
        await page.goto("https://rs.bau.edu.bd/pages/faculty")
        html_a = await page.evaluate("() => document.body.innerHTML")
        
        # Let's check Agron (Layout B)
        await page.goto("https://agron.bau.edu.bd/pages/faculty")
        html_b = await page.evaluate("() => document.body.innerHTML")
        
        with open('artifacts/html_a.html', 'w', encoding='utf-8') as f:
            f.write(html_a)
            
        with open('artifacts/html_b.html', 'w', encoding='utf-8') as f:
            f.write(html_b)
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
