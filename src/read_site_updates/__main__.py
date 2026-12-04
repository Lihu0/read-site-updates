import asyncio

from .scraper import scrape_site
from .handlers import URL_HANDLERS


async def main() -> None:
    url = "https://quotes.toscrape.com/js/"
    result = await scrape_site(url, URL_HANDLERS[url])
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
