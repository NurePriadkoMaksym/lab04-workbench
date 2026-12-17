# Робоче місце UX-дизайнера (просунутий крок 15).
# Сховище Obsidian і індекс Chroma підключаються томами, ключ — через --env-file.
#   docker build -t a11y-workbench .
#   docker run --rm -p 8501:8501 --env-file .env \
#     -e OBSIDIAN_VAULT=/data/vault -e CHROMA_PATH=/data/chroma -e WORKBENCH_DB=/data/db/workbench.db \
#     -v D:/LLM/kb-vault:/data/vault \
#     -v D:/LLM/lab02-knowledge/kb-agent/chroma_data:/data/chroma \
#     -v workbench-db:/data/db \
#     a11y-workbench
# Демонстраційний режим без ключа і бази знань:
#   docker run --rm -p 8501:8501 a11y-workbench demo
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app \
    UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY app ./app
COPY kb ./kb
COPY workbench ./workbench
COPY samples ./samples
COPY tests/__init__.py tests/demo_app.py tests/demo_support.py tests/fake_llm.py tests/fixtures.py ./tests/
COPY tests/demo_vault ./tests/demo_vault
COPY streamlit_app.py ./
COPY .streamlit ./.streamlit
COPY docker-entrypoint.sh /usr/local/bin/

# користувач без прав root; томи для сховища, індексу і журналу
RUN useradd --create-home --uid 10001 workbench \
 && mkdir -p /data/vault /data/chroma /data/db /data/demo \
 && chown -R workbench:workbench /data /app \
 && chmod +x /usr/local/bin/docker-entrypoint.sh
USER workbench
ENV PATH=/opt/venv/bin:$PATH WORKBENCH_DB=/data/db/workbench.db WORKBENCH_DEMO_DIR=/data/demo
VOLUME ["/data/vault", "/data/chroma", "/data/db"]
EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health')"
ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["real"]
