import asyncio

from playwright.async_api import Browser
from playwright.async_api import Error as PlaywrightError

from .handlers import Handler


async def scrape_site(browser: Browser, url: str, handler: Handler) -> dict:
    page = await browser.new_page()
    try:
        await page.goto(url, wait_until="domcontentloaded")

        return await handler(page)
    finally:
        await page.close()


async def scrape_many(
    browser: Browser, handlers: dict[str, Handler], concurrency: int = 5
) -> dict[str, dict]:
    if concurrency < 1:
        raise ValueError("concurrency must be positive")

    semaphore = asyncio.Semaphore(concurrency)

    async def _bounded_scrape(url: str, handler: Handler) -> dict | None:
        async with semaphore:
            try:
                return await scrape_site(browser, url, handler)
            except PlaywrightError:
                return None

    tasks = [_bounded_scrape(url, handler) for url, handler in handlers.items()]
    results = await asyncio.gather(*tasks)

    return {
        url: result
        for url, result in zip(handlers.keys(), results)
        if result is not None
    }
