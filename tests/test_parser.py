"""parser 模块的单元测试。"""

from __future__ import annotations

from web_info_extractor.parser import parse_html, parse_links, parse_title

SAMPLE_HTML = """
<html>
  <head><title>Example Page</title></head>
  <body>
    <a href="/docs">Documentation</a>
    <a href="https://example.com/about">About</a>
    <a href="/docs">Documentation</a>
  </body>
</html>
"""


def test_parse_title_returns_title_text() -> None:
    assert parse_title(SAMPLE_HTML) == "Example Page"


def test_parse_title_without_title_returns_empty_string() -> None:
    assert parse_title("<html><body><p>没有标题</p></body></html>") == ""


def test_parse_links_converts_relative_and_deduplicates() -> None:
    links = parse_links(SAMPLE_HTML, "https://example.com/")
    assert links == ["https://example.com/docs", "https://example.com/about"]
    assert len(links) == 2


def test_parse_links_keeps_first_occurrence_order() -> None:
    html = '<a href="/b">b</a><a href="/a">a</a><a href="/b">b</a>'
    assert parse_links(html, "https://example.com/root/") == [
        "https://example.com/b",
        "https://example.com/a",
    ]


def test_parse_links_filters_empty_and_non_http_hrefs() -> None:
    html = """
    <a href="">空</a>
    <a href="   ">空白</a>
    <a href="mailto:someone@example.com">邮件</a>
    <a href="javascript:void(0)">脚本</a>
    <a href="/real">真实链接</a>
    """
    assert parse_links(html, "https://example.com/") == ["https://example.com/real"]


def test_parse_links_on_page_without_links_returns_empty_list() -> None:
    assert parse_links("<html><body><p>无链接</p></body></html>", "https://a.com") == []


def test_parse_html_returns_title_and_links() -> None:
    title, links = parse_html(SAMPLE_HTML, "https://example.com/")
    assert title == "Example Page"
    assert links == ["https://example.com/docs", "https://example.com/about"]


def test_parse_html_without_title_returns_empty_title() -> None:
    title, links = parse_html('<p><a href="/x">x</a></p>', "https://example.com/")
    assert title == ""
    assert links == ["https://example.com/x"]
