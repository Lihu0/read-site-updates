import asyncio
import sys

import css_inline
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.async_api import async_playwright

from .handlers import URL_HANDLERS
from .mailer import send_mail
from .paths import PACKAGE_DIR
from .results import diff_data, save_data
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
    diff = diff_data(current_data)

    if not diff:
        save_data(current_data)
        sys.exit(0)

    env = Environment(
        loader=FileSystemLoader(PACKAGE_DIR / "templates"),
        autoescape=select_autoescape(),
    )
    inliner = css_inline.CSSInliner(
        resolve_css_variables=True,
        keep_classes=False,
        apply_width_attributes=True,
        apply_height_attributes=True,
        minify_css=True,
    )

    template = env.get_template("email_site_update.html")
    raw_html = template.render(diff=diff)
    email_html = inliner.inline(raw_html)

    send_mail(subject="Updates Detected", body=email_html)
    save_data(current_data)
