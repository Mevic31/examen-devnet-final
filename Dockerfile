# Dockerfile optimisé pour Net-Check Dashboard
# Basé sur Python 3.11 Alpine pour une image légère et sécurisée

# Étape 1: Build stage avec dépendances
FROM python:3.11-alpine AS builder

# Définir les variables d'environnement
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Installer les dépendances système nécessaires
RUN apk add --no-cache \
    gcc \
    musl-dev \
    postgresql-dev \
    libffi-dev \
    && rm -rf /var/cache/apk/*

# Créer le répertoire de l'application
WORKDIR /app

# Copier uniquement les fichiers de dépendances
COPY requirements.txt .

# Installer les dépendances Python dans un environnement virtuel
RUN python -m venv /venv \
    && /venv/bin/pip install --upgrade pip \
    && /venv/bin/pip install -r requirements.txt

# Étape 2: Runtime stage (image finale)
FROM python:3.11-alpine AS runtime

# Définir les variables d'environnement pour la production
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/venv/bin:$PATH" \
    FLASK_ENV=production

# Créer un utilisateur non-root pour la sécurité
RUN addgroup -g 1000 appgroup && \
    adduser -D -s /bin/sh -u 1000 -G appgroup appuser

# Installer les dépendances runtime uniquement
RUN apk add --no-cache \
    postgresql-client \
    curl \
    netcat-openbsd \
    && rm -rf /var/cache/apk/*

# Créer le répertoire de l'application
WORKDIR /app

# Copier l'environnement virtuel depuis le builder
COPY --from=builder /venv /venv

# Copier les fichiers de l'application
COPY . .

# Copier explicitement les templates (pour être sûr)
COPY templates/ /app/templates/
COPY static/ /app/static/

# Changer le propriétaire des fichiers
RUN chown -R appuser:appgroup /app

# Basculer vers l'utilisateur non-root
USER appuser

# Exposer le port Flask
EXPOSE 5000

# Variables d'environnement par défaut
ENV DATABASE_URL=postgresql://netcheck:password@db:5432/netcheck_db \
    DB_HOST=db \
    DB_PORT=5432 \
    DB_NAME=netcheck_db \
    DB_USER=netcheck \
    DB_PASSWORD=password \
    SECRET_KEY=change-me-in-production

# Commande de santé pour Docker
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/api/stats || exit 1

# Script d'entrée pour gérer l'initialisation de la base de données
COPY entrypoint.sh /app/entrypoint.sh

# Point d'entrée (le script sera exécuté directement)
ENTRYPOINT ["/bin/sh", "/app/entrypoint.sh"]
