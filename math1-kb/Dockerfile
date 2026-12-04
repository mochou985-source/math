FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 BIND_HOST=0.0.0.0
WORKDIR /app
COPY requirements-http.txt ./
RUN pip install --no-cache-dir -r requirements-http.txt \
 && useradd --system --no-create-home mcpservice
COPY bundle.py mcp_server.py http_server.py ./
COPY scripts ./scripts
COPY corpus-*.part ./
USER mcpservice
EXPOSE 10000
CMD ["python", "http_server.py"]
