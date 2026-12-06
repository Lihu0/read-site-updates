import asyncio

from playwright.async_api import async_playwright

from .handlers import URL_HANDLERS
from .scraper import scrape_many


async def main() -> None:
    async with async_playwright() as playwright:
        # * You might need to set headless to False for some websites
        browser = await playwright.chromium.launch(headless=True)

        try:
            results = await scrape_many(browser, URL_HANDLERS)
        finally:
            await browser.close()

    print(results)


if __name__ == "__main__":
    asyncio.run(main())
