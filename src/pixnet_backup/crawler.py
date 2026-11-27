from __future__ import annotations

import asyncio
import logging
import random
from collections.abc import Awaitable, Callable

import httpx

from .checkpoint import Checkpoint
from .models import Article
from .parser import collect_post_links, find_next_page, parse_article

logger = logging.getLogger(__name__)
USER_AGENT = "pixnet-backup-app/0.1"


class Fetcher:
    def __init__(self, client: httpx.AsyncClient, retries: int = 3) -> None:
        self.client = client
        self.retries = retries

    async def get(self, url: str) -> str:
        for attempt in range(self.retries + 1):
            try:
                response = await self.client.get(url)
                if response.status_code == 429 or response.status_code >= 500:
                    response.raise_for_status()
                response.raise_for_status()
                return response.text
            except (httpx.TimeoutException, httpx.NetworkError, httpx.HTTPStatusError):
                if attempt >= self.retries:
                    raise
                delay = 2**attempt + random.uniform(0, 0.5)
                logger.warning("Request failed for %s; retrying in %.1fs", url, delay)
                await asyncio.sleep(delay)
        raise RuntimeError("unreachable")


async def crawl(
    start_url: str,
    checkpoint: Checkpoint,
    *,
    min_delay: float = 1.5,
    max_delay: float = 3.0,
    limit: int | None = None,
    on_progress: Callable[[int, int], Awaitable[None]] | None = None,
) -> list[Article]:
    if limit is not None and limit < 1:
        raise ValueError("limit must be greater than zero")
    headers = {"User-Agent": USER_AGENT}
    async with httpx.AsyncClient(headers=headers, timeout=30, follow_redirects=True) as client:
        fetcher = Fetcher(client)
        links: set[str] = set()
        visited_pages: set[str] = set()
        page_url: str | None = start_url
        while page_url:
            if page_url in visited_pages:
                break
            visited_pages.add(page_url)
            html = await fetcher.get(page_url)
            links.update(collect_post_links(html, page_url))
            page_url = find_next_page(html, page_url)
        logger.info("Found %d article URLs", len(links))
        selected_urls = sorted(links)
        if limit is not None:
            selected_urls = selected_urls[:limit]
        articles: list[Article] = [
            cached
            for url in selected_urls
            if (cached := checkpoint.get_article(url)) is not None
        ]
        pending = [url for url in selected_urls if checkpoint.get_article(url) is None]
        for index, url in enumerate(pending, 1):
            try:
                article = parse_article(await fetcher.get(url), url)
                articles.append(article)
                checkpoint.mark_completed(url, article)
                logger.info("Progress: %d/%d (%s)", index, len(pending), url)
                if on_progress:
                    await on_progress(index, len(pending))
            except Exception:
                logger.exception("Failed to parse article: %s", url)
            if index < len(pending):
                await asyncio.sleep(random.uniform(min_delay, max_delay))
        return articles
