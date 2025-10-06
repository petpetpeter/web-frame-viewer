FROM python:3.11-slim

WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn
COPY viewer_server.py .

EXPOSE 5000
CMD ["uvicorn", "viewer_server:app", "--host", "0.0.0.0", "--port", "5000"]
