import asyncio
import json
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        faculty_data = None
        teachers_data = None
        
        # Listen for the specific API responses
        async def handle_response(response):
            nonlocal faculty_data, teachers_data
            if "faculty_with_departments" in response.url and response.status == 200:
                print("Captured faculty_with_departments")
                faculty_data = await response.json()
            elif "teachers/inservice" in response.url and response.status == 200:
                print("Captured teachers/inservice")
                teachers_data = await response.json()

        page.on("response", handle_response)
        
        print("Navigating...")
        await page.goto("https://am.bau.edu.bd/pages/faculty", wait_until="networkidle", timeout=60000)
        
        await page.wait_for_timeout(2000)
        
        with open("faculty_data.json", "w") as f:
            json.dump(faculty_data, f, indent=2)
            
        with open("teachers_data.json", "w") as f:
            json.dump(teachers_data, f, indent=2)
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
