from datetime import datetime

from pixnet_backup.checkpoint import Checkpoint
from pixnet_backup.models import Article


def test_checkpoint_persists_article_cache(tmp_path) -> None:
    article = Article(
        url="https://example.test/blog/posts/1",
        title="文章",
        date=datetime(2022, 1, 1),
        body="<p>內容</p>",
    )
    path = tmp_path / "progress.json"
    Checkpoint(path).mark_completed(article.url, article)

    restored = Checkpoint(path)
    assert restored.contains(article.url)
    assert restored.get_article(article.url) == article
