FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY examples ./examples

RUN pip install --no-cache-dir -e .

EXPOSE 8080

CMD ["ragbench", "serve", "--report", "reports/latest_report.json", "--host", "0.0.0.0", "--port", "8080"]
