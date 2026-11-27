from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .models import Article, format_mt_datetime


def render_article(article: Article) -> str:
    tags = ",".join(f'"{tag}"' for tag in article.tags)
    lines = [
        f"TITLE: {article.title}",
        f"AUTHOR: {article.author}",
        f"DATE: {format_mt_datetime(article.date)}",
        f"PRIMARY CATEGORY: {article.primary_category}",
        f"TAGS: {tags}",
        "STATUS: publish",
        "ALLOW PINGS: 1",
        "CONVERT BREAKS: 0",
        "-----",
        "BODY:",
        article.body,
        "",
        "-----",
    ]
    lines.append("--------")
    return "\n".join(lines)


def render_export(articles: list[Article]) -> str:
    ordered_articles = sorted(articles, key=lambda article: article.date, reverse=True)
    return "\n".join(render_article(article) for article in ordered_articles) + ("\n" if articles else "")


def export_file(articles: list[Article], output_dir: Path, now: datetime | None = None) -> Path:
    timestamp = (now or datetime.now()).strftime("%Y%m%d%H%M%S")
    path = output_dir / f"blog-export-mt-{timestamp}.txt"
    output_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(render_export(articles), encoding="utf-8", newline="\n")
    return path
