# 使用官方 Python 3.13 精简镜像作为基础镜像
FROM python:3.13-slim

# 在镜像内安装 uv，用它统一管理依赖与虚拟环境
RUN pip install --no-cache-dir uv==0.14.0

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 先只复制依赖声明文件，让依赖安装层可以命中构建缓存
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

# 再复制源码与测试代码（宿主机的 .venv 由 .dockerignore 排除）
COPY README.md AGENTS.md ./
COPY src ./src
COPY tests ./tests

# 安装项目本身（含 pytest 等开发依赖，uv sync 默认包含 dev 组）
RUN uv sync --frozen

# 容器默认行为：运行全部自动化测试
CMD ["uv", "run", "--no-sync", "pytest", "-q"]
