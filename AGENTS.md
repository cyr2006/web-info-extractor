# AGENTS.md

## 项目目标

`web-info-extractor` 是一个 Python 命令行小工具：输入一个网页 URL，输出该页面的标题、页面内有效超链接的绝对地址列表，以及去重后的链接数量。目标是"小而完整"——功能边界清晰、行为可验证，而不是堆功能。

## 主要功能

1. 使用 `requests` 发送 HTTP 请求获取网页 HTML，请求必须带超时（默认 10 秒）。
2. 使用 `beautifulsoup4` 解析 HTML，提取 `<title>` 文本与所有 `<a>` 标签的 `href`。
3. 相对链接转换为绝对链接，仅保留 `http`/`https` 链接，并按首次出现顺序去重。
4. 请求失败（超时、连接错误、非 2xx）时抛出 `FetchError`，不静默返回空结果。

## 开发工具

- 环境与依赖管理：`uv`（`uv sync`、`uv add`、`uv run`）
- 测试：`pytest` + `pytest-cov`
- 代码质量：`Ruff`（lint + format），`pre-commit` 钩子

## 项目结构（实际）

```text
web-info-extractor/
├── AGENTS.md                    # 本文件
├── README.md                    # 使用说明
├── pyproject.toml               # 依赖、Ruff、pytest、coverage 配置
├── uv.lock                      # 锁定依赖版本，保证环境可复现
├── .pre-commit-config.yaml      # 提交前 Ruff 检查
├── src/web_info_extractor/
│   ├── __init__.py              # 导出公共接口
│   ├── parser.py                # 纯字符串 HTML 解析（无网络）
│   ├── extractor.py             # HTTP 获取 + 结果对象 PageInfo
│   └── cli.py                   # 命令行入口，返回退出码
└── tests/
    ├── test_parser.py           # 解析函数测试
    ├── test_extractor.py        # 用 FakeSession 替身测试抓取与异常
    └── test_cli.py              # 命令行退出码与输出测试
```

## 常用命令

```bash
uv sync                                            # 恢复环境
uv run pytest                                      # 运行测试
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run ruff check .                                # 静态检查
uv run ruff format --check .                       # 格式检查
uv run pre-commit run --all-files                  # 提交前检查
uv run web-info-extractor https://example.com/     # 运行工具
```

## 编码规范

- 源码放在 `src/web_info_extractor/`，测试放在 `tests/`。
- HTML 解析逻辑（`parser.py`）与 HTTP 请求逻辑（`extractor.py`）保持分离，前者只处理字符串。
- 函数与类写简短中文 docstring；变量用 `snake_case`，类用 `PascalCase`。
- 行宽 88（`line-length = 88`），公共函数带类型注解。
- 核心业务代码控制在 100 行左右，不超过 150 行（不含测试与配置）。

## 测试与覆盖率要求

- 自行编写的业务代码**语句覆盖率必须达到 100%**，**分支覆盖率不低于 50%**（当前为 100%）。
- 测试不得依赖真实网站：HTTP 请求一律用 `FakeSession` / `FakeResponse` 替身，或 `monkeypatch` 替换 `WebInfoExtractor.extract`。
- 必测场景：正常页面、缺少标题、无有效链接、相对链接与重复链接、非 http/https 链接、请求超时与 4xx/5xx 响应。
- 断言必须检查功能结果（标题文本、链接顺序与数量、异常类型、退出码），不得为凑覆盖率写无断言测试。

## 质量检查要求

- Ruff 配置：`line-length = 88`，`select = ["E4", "E7", "E9", "F"]`；`uv run ruff check .` 与 `uv run ruff format --check .` 必须全部通过。
- pre-commit 已安装（`uv run pre-commit install`），钩子在每次 `git commit` 前执行 Ruff Lint 与 Format 检查；检查不通过时禁止提交。
- 不得使用 `# pragma: no cover`、覆盖率排除配置等手段人为美化数字。

## 对 Coding Agent 的要求

- 动手前先读本文件；每次改动只围绕当前任务，保持最小改动面。
- 不擅自扩大功能范围：不加 GUI、不加 Web 服务、不引入 `requests` 与 `beautifulsoup4` 之外的新运行时依赖。
- 新增或修改行为必须配套测试，并保证覆盖率要求不被破坏。
- 提交前运行 `uv run pytest`、`uv run ruff check .`、`uv run ruff format --check .`，全部通过再提交。
- 完成后说明：改了哪些文件、为什么这样改、用什么命令验证过、结果如何。
