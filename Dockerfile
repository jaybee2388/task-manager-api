FROM python:3.15-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY wsgi.py .
COPY migrations ./migrations

EXPOSE 8000

CMD gunicorn -w 3 -b 0.0.0.0:${PORT:-8000} wsgi:app
