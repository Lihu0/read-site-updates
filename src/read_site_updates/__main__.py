import asyncio

from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.async_api import async_playwright
from premailer import transform

from .handlers import URL_HANDLERS
from .mailer import send_mail
from .paths import PACKAGE_DIR
from .results import diff_and_save
from .scraper import scrape_many


async def scrape_registered_sites() -> dict[str, dict]:
    async with async_playwright() as playwright:
        # * You might need to set headless to False for some websites
        browser = await playwright.chromium.launch(headless=True)

        try:
            data = await scrape_many(browser, URL_HANDLERS)
        finally:
            await browser.close()

    return data


if __name__ == "__main__":
    current_data = asyncio.run(scrape_registered_sites())
    diff = diff_and_save(current_data)

    env = Environment(
        loader=FileSystemLoader(PACKAGE_DIR / "templates"),
        autoescape=select_autoescape(),
    )
    template = env.get_template("email_site_update.html")

    raw_html = template.render(diff=diff)
    email_html = transform(raw_html)

    send_mail(subject="Updates Detected", body=email_html)
