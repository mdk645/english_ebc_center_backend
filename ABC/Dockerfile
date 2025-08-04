# Étape 1 : Utiliser Python 3.11 compatible avec supabase-py
FROM python:3.11.9-slim-bookworm


# Étape 2 : Variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=100 \
    VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

# Étape 3 : Dépendances système
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Étape 4 : Environnement virtuel
RUN python -m venv --copies $VIRTUAL_ENV

# Étape 5 : Répertoire de travail
WORKDIR /app

# Étape 6 : Copier requirements.txt
COPY requirements.txt .

# Étape 7 : Installer les dépendances Python
RUN pip install --upgrade pip && pip install -r requirements.txt

# Étape 8 : Copier les fichiers de projet
COPY . .

# Étape 9 : Exposer le port et démarrer Gunicorn
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "ABC.wsgi:application"]
