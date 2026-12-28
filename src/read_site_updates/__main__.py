import asyncio
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

import css_inline
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.async_api import async_playwright

from .handlers import URL_HANDLERS
from .mailer import send_mail
from .paths import BASE_DIR, PACKAGE_DIR
from .results import diff_data, save_data
from .scraper import scrape_many

logger = logging.getLogger(__name__)


async def scrape_registered_sites() -> dict[str, dict]:
    async with async_playwright() as playwright:
        logger.debug("Opening browser...")

        # * You might need to set headless to False for some websites
        browser = await playwright.chromium.launch(headless=True)

        try:
            data = await scrape_many(browser, URL_HANDLERS)
        finally:
            logger.debug("Closing browser...")
            await browser.close()

    return data


def setup_logging(
    path: Path = BASE_DIR / "logs" / "app.log",
    level: int = logging.INFO,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    backup_count = 5
    max_bytes = 1024 * 1024  # 1 MiB
    log_format = "%(asctime)s  [%(levelname)s] %(message)s"

    logging.basicConfig(
        level=level,
        format=log_format,
        handlers=[
            RotatingFileHandler(
                path,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding="utf-8",
            ),
            logging.StreamHandler(),
        ],
        force=True,
    )


if __name__ == "__main__":
    try:
        setup_logging()
        logger.info("Starting site update check")
        current_data = asyncio.run(scrape_registered_sites())
        diff = diff_data(current_data)

        if not diff:
            save_data(current_data)
            logger.info("No updates detected")
            raise SystemExit(0)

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

        logger.info("Program finished successfully")
    except Exception:
        logger.exception("Uncaught exception during update check")
        raise SystemExit(1)
