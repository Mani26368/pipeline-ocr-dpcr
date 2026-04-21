FROM python:3.11-slim

# Dépendances système (Tesseract + langue française)
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-fra \
    libgl1 \
    libglib2.0-0 \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Code du pipeline
COPY . .

# Port exposé
EXPOSE 5000

# Démarrage avec gunicorn (production Render)
CMD gunicorn --bind 0.0.0.0:$PORT --workers 1 --timeout 120 api:app
