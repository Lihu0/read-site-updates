from collections.abc import Awaitable, Callable

from playwright.async_api import Page

type Handler = Callable[[Page], Awaitable[dict]]


async def handle_quotes(page: Page) -> dict:
    quote_elements = await page.locator(".quote").all()
    quotes = [
        {
            "text": await quote_element.locator(".text").inner_text(),
            "author": await quote_element.locator(".author").inner_text(),
            "tags": await quote_element.locator(".tag").all_inner_texts(),
        }
        for quote_element in quote_elements
    ]

    heading = page.get_by_role("heading", level=1).first
    heading_text = await heading.inner_text()

    return {
        "heading": heading_text,
        "quotes": quotes,
        "total_quotes": len(quotes),
    }


URL_HANDLERS: dict[str, Handler] = {
    "https://quotes.toscrape.com/js/": handle_quotes,
}
