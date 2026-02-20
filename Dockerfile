# --- Build Stage ---
FROM python:3.11-slim as builder

WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# --- Final Stage ---
FROM python:3.11-slim

RUN useradd -m appuser
USER appuser

WORKDIR /app
COPY --from=builder /root/.local /home/appuser/.local
COPY src/ /app/src/

ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONPATH=/app/src

CMD ["python", "src/handler.py"]