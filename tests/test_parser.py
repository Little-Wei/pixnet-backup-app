from pixnet_backup.parser import collect_post_links, parse_article


HTML = """
<html><head><title>電腦村莊</title>
<meta property="og:title" content="文章標題">
<meta name="keywords" content="標籤,另一個標籤">
</head><body>
<h1>電腦村莊</h1>
<time datetime="2022-03-19T00:15:00">2022/03/19</time>
<ul><li>個人分類：<a>教學</a></li></ul>
<div class="article-tag"><a>標籤</a></div>
<div id="article-content-inner"><p>內容</p><script>bad()</script>
<div class="social-share">share</div></div>
</body></html>
"""


def test_collect_post_links_filters_non_posts() -> None:
    html = '<a href="/blog/posts/1">one</a><a href="/blog/album/2">album</a><a href="/blog/posts/1#x">duplicate</a>'
    assert collect_post_links(html, "https://example.test/blog") == {"https://example.test/blog/posts/1"}


def test_parse_article_removes_scripts_and_social_controls() -> None:
    article = parse_article(HTML, "https://example.test/blog/posts/1")
    assert article.title == "文章標題"
    assert article.primary_category == "教學"
    assert article.tags == ["標籤", "另一個標籤"]
    assert article.body == "<p>內容</p>"


def test_parse_article_uses_article_title_before_site_heading() -> None:
    html = """
    <html><head><title>電腦村莊</title></head><body>
    <h1>電腦村莊</h1>
    <h1 class="post-title">文章標題</h1>
    <time datetime="2022-03-19T00:15:00"></time>
    <div class="article-content-inner">內容</div>
    </body></html>
    """

    article = parse_article(html, "https://example.test/blog/posts/1")

    assert article.title == "文章標題"


def test_parse_article_body_starts_at_first_paragraph() -> None:
    html = """
    <html><body>
    <time datetime="2022-03-19T00:15:00"></time>
    <div class="article-content">
        <div id="article-content-inner">
            <div class="article-header">多餘內容</div>
            <p>第一段</p>
            <p>第二段</p>
        </div>
    </div>
    </body></html>
    """

    article = parse_article(html, "https://example.test/blog/posts/1")

    assert article.body == "<p>第一段</p>\n<p>第二段</p>"
