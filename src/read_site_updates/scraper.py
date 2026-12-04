from playwright.async_api import async_playwright

from .handlers import Handler


async def scrape_site(url: str, handler: Handler) -> dict:
    async with async_playwright() as playwright:
        # * You might need to set headless to False for some websites
        browser = await playwright.chromium.launch(headless=True)

        try:
            page = await browser.new_page()
            await page.goto(url, wait_until="domcontentloaded")

            return await handler(page)
        finally:
            await browser.close()
