# Étape 1 : installation des dépendances dans /install
FROM python:3.13-slim AS build
WORKDIR /src
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Étape 2 : image finale, sans les fichiers de l'étape build
FROM python:3.13-slim
# Applique les correctifs de sécurité Debian sortis depuis la publication de l'image de base
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=build /install /usr/local
COPY app ./app
COPY wsgi.py .
# Utilisateur non root
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin vinci
USER 10001

ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    VINCITASKS_DB=/tmp/vincitasks.db \
    PYTHONUNBUFFERED=1

EXPOSE 8000

# curl n'existe pas dans l'image slim, on utilise donc Python
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"]

CMD ["gunicorn", "-b", "0.0.0.0:8000", "wsgi:app"]