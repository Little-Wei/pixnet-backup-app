from __future__ import annotations

import json
from pathlib import Path

from .models import Article


class Checkpoint:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.completed: set[str] = set()
        self.articles: dict[str, Article] = {}
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            self.completed = set(data.get("completed", []))
            self.articles = {
                url: Article.model_validate(article)
                for url, article in data.get("articles", {}).items()
            }

    def contains(self, url: str) -> bool:
        return url in self.completed

    def get_article(self, url: str) -> Article | None:
        return self.articles.get(url)

    def mark_completed(self, url: str, article: Article) -> None:
        self.completed.add(url)
        self.articles[url] = article
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(
                {
                    "completed": sorted(self.completed),
                    "articles": {
                        article_url: value.model_dump(mode="json")
                        for article_url, value in self.articles.items()
                    },
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        temporary.replace(self.path)
