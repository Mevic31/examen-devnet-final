#!/usr/bin/env python3
"""
Point d'entrée principal de l'application Net-Check Dashboard
"""

from app import app, db
from app.models import Target, MonitoringResult
import os

def create_tables():
    """Créer les tables de la base de données si elles n'existent pas"""
    with app.app_context():
        db.create_all()
        print("Tables de la base de données créées avec succès!")

def init_sample_data():
    """Initialiser des données d'exemple pour démonstration"""
    with app.app_context():
        # Vérifier si des données existent déjà
        if Target.query.first():
            print("Des données existent déjà dans la base de données.")
            return
        
        # Ajouter des cibles d'exemple
        sample_targets = [
            Target(name="Google DNS", address="8.8.8.8", target_type="ip"),
            Target(name="Cloudflare DNS", address="1.1.1.1", target_type="ip"),
            Target(name="Google", address="google.com", target_type="url"),
            Target(name="GitHub", address="github.com", target_type="url"),
            Target(name="Localhost", address="127.0.0.1", target_type="ip"),
        ]
        
        for target in sample_targets:
            db.session.add(target)
        
        db.session.commit()
        print("Données d'exemple initialisées avec succès!")

if __name__ == '__main__':
    # Mode de fonctionnement
    mode = os.environ.get('FLASK_ENV', 'development')
    
    if mode == 'development':
        # En développement, créer les tables et initialiser les données
        create_tables()
        init_sample_data()
        
        # Démarrer l'application Flask
        print("Démarrage de Net-Check Dashboard en mode développement...")
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        # En production, utiliser gunicorn
        print("Démarrage de Net-Check Dashboard en mode production...")
        app.run(host='0.0.0.0', port=5000)
