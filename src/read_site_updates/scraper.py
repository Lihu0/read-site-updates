import asyncio
import logging

from playwright.async_api import Browser

from .handlers import Handler

logger = logging.getLogger(__name__)


async def scrape_site(browser: Browser, url: str, handler: Handler) -> dict:
    page = None
    try:
        page = await browser.new_page()
        logger.debug("Scraping %s...", url)
        await page.goto(url, wait_until="domcontentloaded")

        result = await handler(page)
        logger.info("Successfully scraped %s", url)
        return result
    finally:
        if page is not None:
            try:
                await page.close()
            except Exception:
                logger.exception("Failed to close page for %s", url)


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
            except Exception:
                logger.exception("Failed to scrape %s", url)
                return None

    tasks = [_bounded_scrape(url, handler) for url, handler in handlers.items()]
    results = await asyncio.gather(*tasks)

    successful = {
        url: result
        for url, result in zip(handlers.keys(), results)
        if result is not None
    }

    logger.info(
        "Scraping completed: %d successful, %d failed",
        len(successful),
        len(handlers) - len(successful),
    )

    return successful
