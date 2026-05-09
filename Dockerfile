FROM python:3.12-slim

WORKDIR /app

RUN pip install uv

COPY pyproject.toml .
COPY main.py .
COPY server_remote.py .

RUN uv pip install --system fastmcp httpx

EXPOSE 8000

CMD ["python", "server_remote.py"]
