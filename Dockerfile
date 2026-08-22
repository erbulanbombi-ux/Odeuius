FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ARCHITECTURE.md ./
COPY odeuius_core ./odeuius_core
COPY run_agent.py ./run_agent.py

RUN python -m pip install --no-cache-dir .

VOLUME ["/app/.odeuius"]
ENTRYPOINT ["python", "run_agent.py"]
CMD ["--check-config"]
