import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest
from playwright.async_api import Browser, Page
from playwright.async_api import Error as PlaywrightError

from read_site_updates import scraper
from read_site_updates.handlers import Handler


@pytest.fixture
def mock_browser():
    return MagicMock()


async def _test_handler(page: Page) -> dict:
    return {"html": await page.content()}


@pytest.mark.asyncio
async def test_scrape_site_success(mock_browser):
    mock_page = AsyncMock()
    mock_page.content.return_value = "<h1>Test Content</h1>"
    mock_browser.new_page = AsyncMock(return_value=mock_page)

    result = await scraper.scrape_site(
        mock_browser,
        "https://example.com",
        _test_handler,
    )

    assert result == {"html": "<h1>Test Content</h1>"}

    mock_browser.new_page.assert_awaited_once()
    mock_page.goto.assert_awaited_once_with(
        "https://example.com",
        wait_until="domcontentloaded",
    )
    mock_page.content.assert_awaited_once()
    mock_page.close.assert_awaited_once()


@pytest.mark.asyncio
async def test_scrape_many_success(mock_browser):
    mock_page = AsyncMock()
    mock_page.content.return_value = "<h1>Test Content</h1>"
    mock_browser.new_page = AsyncMock(return_value=mock_page)

    handlers: dict[str, Handler] = {
        "https://example.com": _test_handler,
        "https://example.org": _test_handler,
    }

    results = await scraper.scrape_many(mock_browser, handlers)

    assert results == {
        "https://example.com": {"html": "<h1>Test Content</h1>"},
        "https://example.org": {"html": "<h1>Test Content</h1>"},
    }

    assert mock_browser.new_page.await_count == 2
    assert mock_page.goto.await_count == 2
    assert mock_page.content.await_count == 2
    assert mock_page.close.await_count == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("concurrency", [0, -1])
async def test_scrape_many_rejects_invalid_concurrency(
    mock_browser,
    concurrency,
):
    with pytest.raises(
        ValueError,
        match="concurrency must be positive",
    ):
        await scraper.scrape_many(
            mock_browser,
            {},
            concurrency=concurrency,
        )

    mock_browser.new_page.assert_not_called()


@pytest.mark.asyncio
async def test_scrape_many_respects_concurrency_limit(
    mock_browser,
    monkeypatch,
):
    concurrency = 2
    active = 0
    max_active = 0

    async def _fake_scrape_site(
        browser: Browser,
        url: str,
        handler: Handler,
    ) -> dict:
        nonlocal active, max_active

        active += 1
        max_active = max(max_active, active)

        try:
            await asyncio.sleep(0.02)
            return {"html": f"<h1>{url}</h1>"}
        finally:
            active -= 1

    handlers: dict[str, Handler] = {
        f"https://example{i}.com": _test_handler for i in range(6)
    }

    monkeypatch.setattr(
        scraper,
        "scrape_site",
        _fake_scrape_site,
    )

    results = await scraper.scrape_many(
        mock_browser,
        handlers,
        concurrency=concurrency,
    )

    assert len(results) == 6
    assert max_active == concurrency


@pytest.mark.asyncio
async def test_scrape_many_skips_failed_urls(
    mock_browser,
    caplog,
    monkeypatch,
):
    async def _fake_scrape_site(
        browser: Browser,
        url: str,
        handler: Handler,
    ) -> dict:
        if url == "https://bad.example":
            raise PlaywrightError("navigation failed")

        return {"html": "<h1>Test Content</h1>"}

    monkeypatch.setattr(
        scraper,
        "scrape_site",
        _fake_scrape_site,
    )

    handlers: dict[str, Handler] = {
        "https://good.example": _test_handler,
        "https://bad.example": _test_handler,
    }

    results = await scraper.scrape_many(
        mock_browser,
        handlers,
    )

    assert results == {"https://good.example": {"html": "<h1>Test Content</h1>"}}
    assert "Failed to scrape https://bad.example" in caplog.text
