FROM python:3.12-slim

RUN pip install --upgrade pip
RUN pip install poetry==2.2.1

ENV PYTHONDONTWRITEBYTECODE=1\
    PYTHONUNBUFFERED=1\
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    POETRY_VIRTUALENVS_CREATE=1 \
    POETRY_CACHE_DIR=/tmp/poetry_cache\
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app
COPY pyproject.toml poetry.lock .

RUN poetry config virtualenvs.create false && \
    poetry install --no-root --no-cache

COPY app ./app
COPY alembic.ini .
COPY db_loaddata.json .
COPY load_testdata.py .

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
