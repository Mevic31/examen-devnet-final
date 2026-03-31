#!/bin/sh
set -e

echo "Démarrage de Net-Check Dashboard..."

# Attendre que la base de données soit disponible
echo "Attente de la base de données PostgreSQL..."
while ! nc -z $DB_HOST $DB_PORT; do
    echo "PostgreSQL n'est pas encore disponible - attente..."
    sleep 2
done

echo "PostgreSQL est disponible!"

# Initialiser la base de données si nécessaire
echo "Initialisation de la base de données..."
python -c "
from app import app, db
with app.app_context():
    db.create_all()
    print('Tables créées avec succès!')
"

# Démarrer l'application avec Gunicorn
echo "Démarrage de l'application Flask avec Gunicorn..."
exec gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 120 --access-logfile - --error-logfile - run:app
