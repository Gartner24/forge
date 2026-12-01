FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev \
    && uv run --no-sync python -c "import importlib.metadata as m; print(m.version('forge-mcp'))" > VERSION

# The forge CLI is bind-mounted from the host (see docker-compose.yml), not baked in.
ENV FORGE_MCP_HOST=127.0.0.1 FORGE_MCP_PORT=8008 FASTMCP_SHOW_SERVER_BANNER=false
EXPOSE 8008
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/health' % os.environ['FORGE_MCP_PORT'], timeout=3)"
CMD ["/app/.venv/bin/forge-mcp"]
