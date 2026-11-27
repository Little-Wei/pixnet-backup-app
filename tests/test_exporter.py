from datetime import datetime

from pixnet_backup.exporter import render_article, render_export
from pixnet_backup.models import Article


def test_render_article_uses_mt_structure_and_reply() -> None:
    article = Article(
        url="https://example.test/blog/posts/1",
        title=" Test ",
        date=datetime(2022, 3, 19, 0, 15),
        primary_category="教學",
        tags=["瀏覽器", "adblock"],
        body='<p style="text-align: center;">內容</p>',
    )
    output = render_article(article)
    assert "TITLE: Test" in output
    assert 'TAGS: "瀏覽器","adblock"' in output
    assert "ALLOW COMMENTS:" not in output
    assert "COMMENT:" not in output
    assert output.endswith("-----\n--------")


def test_render_export_orders_articles_by_date_descending() -> None:
    older = Article(
        url="https://example.test/blog/posts/1",
        title="較舊文章",
        date=datetime(2022, 1, 1),
        body="<p>舊</p>",
    )
    newer = Article(
        url="https://example.test/blog/posts/2",
        title="較新文章",
        date=datetime(2023, 1, 1),
        body="<p>新</p>",
    )

    output = render_export([older, newer])

    assert output.index("TITLE: 較新文章") < output.index("TITLE: 較舊文章")
