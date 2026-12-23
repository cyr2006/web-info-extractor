"""网页获取与信息提取。"""

from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import urlparse

import requests

from web_info_extractor.parser import ALLOWED_SCHEMES, parse_html

DEFAULT_TIMEOUT = 10.0


class FetchError(RuntimeError):
    """网页获取失败（网络错误、超时或非 2xx 响应）。"""


@dataclass
class PageInfo:
    """提取结果：来源 URL、标题与去重后的绝对链接。"""

    url: str
    title: str
    links: list[str] = field(default_factory=list)

    @property
    def link_count(self) -> int:
        return len(self.links)

    def format(self) -> str:
        """按作业要求的格式输出：标题、链接数、逐行链接。"""
        lines = [f"Title: {self.title}", f"Links: {self.link_count}"]
        lines.extend(f"- {link}" for link in self.links)
        return "\n".join(lines)


class WebInfoExtractor:
    """获取网页 HTML，并委托 parser 解析标题与链接。"""

    def __init__(
        self,
        timeout: float = DEFAULT_TIMEOUT,
        session: requests.Session | None = None,
    ) -> None:
        self.timeout = timeout
        self._session = session if session is not None else requests.Session()

    def fetch(self, url: str) -> str:
        """获取网页 HTML 文本，失败时抛出 FetchError。"""
        if urlparse(url).scheme not in ALLOWED_SCHEMES:
            raise ValueError(f"只支持 http/https 链接: {url}")
        try:
            response = self._session.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise FetchError(f"获取网页失败: {url}") from exc
        return response.text

    def extract(self, url: str) -> PageInfo:
        """获取并解析网页，返回 PageInfo。"""
        html = self.fetch(url)
        title, links = parse_html(html, url)
        return PageInfo(url=url, title=title, links=links)
