"""cli 模块的测试：monkeypatch 掉真实抓取。"""

from __future__ import annotations

import pytest

from web_info_extractor import cli
from web_info_extractor.extractor import FetchError, PageInfo


def test_main_without_arguments_prints_usage(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cli.main([]) == 2
    assert cli.USAGE in capsys.readouterr().out


def test_main_prints_result(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    info = PageInfo(
        url="https://example.com/", title="Example Page", links=["https://a/1"]
    )

    monkeypatch.setattr(
        cli.WebInfoExtractor, "extract", lambda self, url: info, raising=True
    )

    assert cli.main(["https://example.com/"]) == 0
    out = capsys.readouterr().out
    assert "Title: Example Page" in out
    assert "Links: 1" in out
    assert "- https://a/1" in out


def test_main_reports_fetch_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def boom(self: object, url: str) -> PageInfo:
        raise FetchError(f"获取网页失败: {url}")

    monkeypatch.setattr(cli.WebInfoExtractor, "extract", boom, raising=True)

    assert cli.main(["https://example.com/"]) == 1
    assert "获取网页失败" in capsys.readouterr().err


def test_main_uses_sys_argv_when_argv_is_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["web-info-extractor"])
    assert cli.main() == 2
