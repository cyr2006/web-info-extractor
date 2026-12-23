"""HTML 解析：从页面文本中提取标题与有效超链接。

本模块只处理字符串，不涉及网络请求，便于独立测试。
"""

from __future__ import annotations

from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

ALLOWED_SCHEMES = frozenset({"http", "https"})


def _title_of(soup: BeautifulSoup) -> str:
    """从已解析的文档中取出标题文本，缺少标题时返回空字符串。"""
    title_tag = soup.find("title")
    if title_tag is None:
        return ""
    return title_tag.get_text(strip=True)


def _links_of(soup: BeautifulSoup, base_url: str) -> list[str]:
    """取出 <a> 的有效链接：转绝对地址、仅保留 http/https、按首次出现顺序去重。"""
    links: list[str] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href:
            continue
        absolute = urljoin(base_url, href)
        if urlparse(absolute).scheme not in ALLOWED_SCHEMES:
            continue
        if absolute in seen:
            continue
        seen.add(absolute)
        links.append(absolute)
    return links


def parse_title(html: str) -> str:
    """返回 <title> 的文本，没有标题时返回空字符串。"""
    return _title_of(BeautifulSoup(html, "html.parser"))


def parse_links(html: str, base_url: str) -> list[str]:
    """返回去重后的绝对链接列表。"""
    return _links_of(BeautifulSoup(html, "html.parser"), base_url)


def parse_html(html: str, base_url: str) -> tuple[str, list[str]]:
    """一次解析出标题与链接，避免重复构建 BeautifulSoup 对象。"""
    soup = BeautifulSoup(html, "html.parser")
    return _title_of(soup), _links_of(soup, base_url)
