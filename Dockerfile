FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY quill/ quill/

RUN pip install --no-cache-dir -e .

ENTRYPOINT ["quill"]
CMD ["--help"]

