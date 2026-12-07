from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)

    page = browser.new_page()

    page.goto(
        "https://scholar.google.com/citations?user=n7AsLWAAAAAJ&hl=en",
        wait_until="networkidle"
    )

    input("Solve captcha if needed and press Enter...")

    titles = page.locator("#gsc_a_t a")

    print("Found:", titles.count(), "publications")

    for i in range(min(10, titles.count())):
        print(titles.nth(i).inner_text())

    input("Press Enter to close browser...")

    browser.close()