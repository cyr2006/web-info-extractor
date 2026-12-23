"""web-info-extractor：提取网页标题与有效超链接。"""

from __future__ import annotations

from web_info_extractor.cli import main
from web_info_extractor.extractor import FetchError, PageInfo, WebInfoExtractor
from web_info_extractor.parser import parse_html, parse_links, parse_title

__all__ = [
    "FetchError",
    "PageInfo",
    "WebInfoExtractor",
    "main",
    "parse_html",
    "parse_links",
    "parse_title",
]
