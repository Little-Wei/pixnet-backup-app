from __future__ import annotations

import re
from datetime import datetime
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from .models import Article

POST_PATH = re.compile(r"/blog/posts/(\d+)(?:[/?#]|$)")
DATE_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y/%m/%d %H:%M:%S",
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%Y-%m-%dT%H:%M:%S%z",
    "%Y/%m/%d %H:%M",
    "%Y-%m-%d %H:%M",
)


def _text(node: Tag | None) -> str:
    return node.get_text(" ", strip=True) if node else ""


def _parse_datetime(value: str) -> datetime:
    value = value.strip()
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(value, date_format)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError as exc:
        raise ValueError(f"Unable to parse date: {value!r}") from exc


def collect_post_links(html: str, base_url: str) -> set[str]:
    soup = BeautifulSoup(html, "lxml")
    links: set[str] = set()
    for anchor in soup.select("a[href]"):
        href = urljoin(base_url, anchor["href"]).split("#", 1)[0]
        if POST_PATH.search(href):
            links.add(href.rstrip("/"))
    return links


def find_next_page(html: str, base_url: str) -> str | None:
    soup = BeautifulSoup(html, "lxml")
    link = soup.select_one('a[rel~="next"], a.next, .pagination a:last-child')
    if not link or not link.get("href"):
        return None
    return urljoin(base_url, link["href"])


def _first_text(soup: BeautifulSoup, selectors: tuple[str, ...]) -> str:
    for selector in selectors:
        value = _text(soup.select_one(selector))
        if value:
            return value
    return ""


def _first_meta_content(soup: BeautifulSoup, selectors: tuple[str, ...]) -> str:
    for selector in selectors:
        node = soup.select_one(selector)
        value = node.get("content", "").strip() if node else ""
        if value:
            return value
    return ""


def _metadata_text(soup: BeautifulSoup, labels: tuple[str, ...]) -> str:
    for label in labels:
        node = soup.find(string=re.compile(re.escape(label), re.IGNORECASE))
        if node and isinstance(node.parent, Tag):
            parent_text = node.parent.get_text(" ", strip=True)
            result = re.sub(rf"^{re.escape(label)}\s*[:：]?\s*", "", parent_text, flags=re.I)
            if result != parent_text:
                return result.strip()
    return ""


def _parse_tags(soup: BeautifulSoup) -> list[str]:
    keywords = _first_meta_content(soup, ('meta[name="keywords"]',))
    if keywords:
        return list(dict.fromkeys(tag.strip() for tag in re.split(r"[,，]", keywords) if tag.strip()))

    nodes = soup.select(".article-tag a, .tags a, a[rel='tag'], .article-info .tag a")
    return list(dict.fromkeys(_text(node) for node in nodes if _text(node)))


def _parse_primary_category(soup: BeautifulSoup) -> str:
    for item in soup.select("li"):
        if not re.search(r"個人分類", item.get_text(" ", strip=True)):
            continue
        category = item.select_one("a")
        if category:
            return _text(category)
    return _first_text(soup, (".primary-category a", ".category a", ".article-category a")) or _metadata_text(
        soup, ("分類", "category")
    )


def _parse_body(soup: BeautifulSoup) -> str:
    source = soup.select_one("#article-content-inner") or soup.select_one(
        ".article-content-inner, .article-content, .post-content, article"
    )
    if not source:
        raise ValueError("Article body was not found")
    body = BeautifulSoup(str(source), "lxml")
    for node in body.select("script, .social-share, .share-buttons, .advertisement, [class*='ad-']"):
        node.decompose()
    container = body.select_one("#article-content-inner") or body.select_one(
        ".article-content-inner, .article-content, .post-content, article"
    )
    if not container:
        return ""
    children = list(container.children)
    first_paragraph = next(
        (index for index, child in enumerate(children) if isinstance(child, Tag) and child.name == "p"),
        None,
    )
    if first_paragraph is None:
        return ""
    return "".join(str(child) for child in children[first_paragraph:]).strip()


def parse_article(html: str, url: str) -> Article:
    soup = BeautifulSoup(html, "lxml")
    title = _first_meta_content(
        soup,
        (
            'meta[property="og:title"]',
            'meta[name="twitter:title"]',
        ),
    ) or _first_text(
        soup,
        (
            "h1.article-title",
            "h1.entry-title",
            "h1.post-title",
            ".article-title",
            ".entry-title",
            ".post-title",
            "title",
        ),
    )
    date_text = _first_text(soup, ("time[datetime]", "time", ".publish-date", ".post-date"))
    date_node = soup.select_one("time[datetime]")
    published_meta = soup.select_one('meta[property="article:published_time"], meta[property="og:article:published_time"]')
    date_value = (
        date_node.get("datetime", "")
        if date_node
        else published_meta.get("content", "") if published_meta else date_text
    )
    date = _parse_datetime(date_value)
    return Article(
        url=url,
        title=title,
        date=date,
        primary_category=_parse_primary_category(soup),
        tags=_parse_tags(soup),
        body=_parse_body(soup),
    )
