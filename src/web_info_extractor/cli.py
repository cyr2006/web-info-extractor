"""命令行入口：输入 URL，输出标题与有效链接。"""

from __future__ import annotations

import sys
from collections.abc import Sequence

from web_info_extractor.extractor import FetchError, WebInfoExtractor

USAGE = "用法: uv run web-info-extractor <URL>"


def main(argv: Sequence[str] | None = None) -> int:
    """返回进程退出码：0 成功，1 抓取失败，2 参数错误。"""
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print(USAGE)
        return 2
    try:
        info = WebInfoExtractor().extract(args[0])
    except (FetchError, ValueError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1
    print(info.format())
    return 0
