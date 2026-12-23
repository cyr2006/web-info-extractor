"""extractor 模块的单元测试：用 Fake 替身替代真实 HTTP 请求。"""

from __future__ import annotations

import pytest
import requests

from web_info_extractor.extractor import FetchError, PageInfo, WebInfoExtractor

HTML = """
<html><head><title>Example Page</title></head><body>
<a href="/docs">Documentation</a>
<a href="https://example.com/about">About</a>
<a href="/docs">Documentation</a>
</body></html>
"""


class FakeResponse:
    """Stub：模拟 requests.Response 的 text 与 raise_for_status。"""

    def __init__(self, text: str = "", error: Exception | None = None) -> None:
        self.text = text
        self._error = error
        self.raise_called = False

    def raise_for_status(self) -> None:
        self.raise_called = True
        if self._error is not None:
            raise self._error


class FakeSession:
    """Stub：记录调用参数，返回预置响应或抛出预置异常。"""

    def __init__(
        self,
        response: FakeResponse | None = None,
        exc: Exception | None = None,
    ) -> None:
        self.response = response if response is not None else FakeResponse()
        self.exc = exc
        self.calls: list[tuple[str, float]] = []

    def get(self, url: str, timeout: float) -> FakeResponse:
        self.calls.append((url, timeout))
        if self.exc is not None:
            raise self.exc
        return self.response


def build_extractor(session: FakeSession, timeout: float = 5.0) -> WebInfoExtractor:
    return WebInfoExtractor(timeout=timeout, session=session)


def test_extract_returns_title_and_deduplicated_links() -> None:
    session = FakeSession(FakeResponse(HTML))
    info = build_extractor(session).extract("https://example.com/")

    assert info.title == "Example Page"
    assert info.links == ["https://example.com/docs", "https://example.com/about"]
    assert info.link_count == 2
    assert session.calls == [("https://example.com/", 5.0)]
    assert session.response.raise_called is True


def test_extract_page_without_title_returns_empty_title() -> None:
    session = FakeSession(FakeResponse('<body><a href="/x">x</a></body>'))
    info = build_extractor(session).extract("https://example.com/")

    assert info.title == ""
    assert info.links == ["https://example.com/x"]


def test_extract_page_without_links_returns_empty_list() -> None:
    session = FakeSession(FakeResponse("<html><body><p>无链接</p></body></html>"))
    info = build_extractor(session).extract("https://example.com/")

    assert info.links == []
    assert info.link_count == 0
    assert info.format() == "Title: \nLinks: 0"


def test_extract_wraps_request_exception_in_fetch_error() -> None:
    session = FakeSession(exc=requests.Timeout("超时"))

    with pytest.raises(FetchError):
        build_extractor(session).extract("https://example.com/")


def test_fetch_raises_fetch_error_on_http_error_status() -> None:
    error = requests.HTTPError("404 Client Error")
    session = FakeSession(FakeResponse("", error=error))

    with pytest.raises(FetchError):
        build_extractor(session).fetch("https://example.com/missing")


def test_fetch_rejects_non_http_scheme() -> None:
    session = FakeSession(FakeResponse(HTML))

    with pytest.raises(ValueError):
        build_extractor(session).fetch("ftp://example.com/file")

    assert session.calls == []


def test_format_outputs_expected_layout() -> None:
    info = PageInfo(url="https://a.com", title="T", links=["https://a.com/1"])

    assert info.format() == "Title: T\nLinks: 1\n- https://a.com/1"


def test_default_session_is_created_when_none_given() -> None:
    extractor = WebInfoExtractor(timeout=3.0)

    assert isinstance(extractor._session, requests.Session)
    assert extractor.timeout == 3.0
