# web-info-extractor

一个很小的 Python 命令行工具：输入一个网页 URL，输出该页面的**标题**、页面内**有效超链接的绝对地址**（去重后）以及**链接数量**。

《开源软件开发与技术》（USTB，2026 秋季）课程作业项目。

## 功能

- 用 `requests` 获取网页 HTML（默认 10 秒超时）
- 用 `beautifulsoup4` 解析 HTML，提取 `<title>` 与所有 `<a href>`
- 相对链接转绝对链接，仅保留 `http` / `https`，按首次出现顺序去重
- 没有标题时返回空字符串；没有有效链接时返回空列表
- 请求超时、连接失败、非 2xx 响应统一转成 `FetchError`，并给出非零退出码

## 环境与依赖

需要 Python 3.13+ 与 [uv](https://docs.astral.sh/uv/)：

```bash
uv sync
```

依赖版本锁定在 `uv.lock` 中，可直接复现。

## 运行

```bash
uv run web-info-extractor https://example.com/
```

输出示例：

```text
Title: Example Page
Links: 2
- https://example.com/docs
- https://example.com/about
```

退出码：`0` 成功，`1` 抓取失败，`2` 参数缺失。

## 测试与质量检查

```bash
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```

当前测试 20 个用例，语句覆盖率与分支覆盖率均为 100%，测试全部用替身对象模拟 HTTP，不访问真实网站。

## 代码结构

```text
src/web_info_extractor/
├── parser.py      # 纯字符串 HTML 解析，无网络
├── extractor.py   # HTTP 获取 + PageInfo 结果对象
└── cli.py         # 命令行入口与退出码
tests/             # pytest 用例
AGENTS.md          # 项目级 Agent 指令
```
