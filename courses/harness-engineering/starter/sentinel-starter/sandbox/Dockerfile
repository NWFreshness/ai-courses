# Sentinel in a box: no compilers, no root, nothing writable but /tmp and /out.
# Build from the repo root:  docker build -f sandbox/Dockerfile -t sentinel .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
COPY pyproject.toml ./
COPY sentinel ./sentinel
RUN pip install ".[openai]" \
 && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin sentinel

# Fixtures and runbooks are mounted read-only at run time; reports go to /out.
ENV SENTINEL_RUNBOOKS=/data/runbooks
USER 10001
ENTRYPOINT ["python", "-m", "sentinel.cli"]
