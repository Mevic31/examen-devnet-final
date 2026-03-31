#!/usr/bin/env python3
"""
Script de test simple pour valider l'application Net-Check Dashboard
sans dépendance à la base de données
"""

import sys
import os

# Ajouter le répertoire courant au Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test des imports des modules principaux"""
    try:
        import app
        print("Import app reussi")
        
        from app.models import Target, MonitoringResult
        print("Import models reussi")
        
        from app.monitoring import NetworkMonitor
        print("Import monitoring reussi")
        
        return True
    except Exception as e:
        print(f"Erreur d'import: {e}")
        return False

def test_monitoring():
    """Test du module de monitoring"""
    try:
        from app.monitoring import NetworkMonitor
        monitor = NetworkMonitor(timeout=2)
        
        # Test avec une adresse IP connue
        status, response_time, error = monitor.ping_host("8.8.8.8")
        print(f"Test ping Google DNS: {status} - {response_time}ms")
        
        # Test avec une URL connue
        status, response_time, error = monitor.check_url("google.com")
        print(f"Test HTTP Google: {status} - {response_time}ms")
        
        return True
    except Exception as e:
        print(f"Erreur monitoring: {e}")
        return False

def test_models():
    """Test des modèles SQLAlchemy"""
    try:
        from app.models import Target, MonitoringResult
        
        # Test de création d'instances (sans base de données)
        target = Target(name="Test", address="8.8.8.8", target_type="ip")
        print(f"Model Target cree: {target.name}")
        
        result = MonitoringResult(
            target_id=1, 
            status="online", 
            response_time=50.5
        )
        print(f"Model MonitoringResult cree: {result.status}")
        
        return True
    except Exception as e:
        print(f"Erreur models: {e}")
        return False

def test_flask_config():
    """Test de la configuration Flask"""
    try:
        from app import app
        
        # Test de la configuration sans se connecter à la BDD
        with app.test_request_context():
            assert app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] == False
            print("Configuration Flask valide")
        
        return True
    except Exception as e:
        print(f"Erreur Flask config: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("Tests de validation Net-Check Dashboard")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Monitoring", test_monitoring),
        ("Models", test_models),
        ("Flask Config", test_flask_config),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\nTest: {test_name}")
        result = test_func()
        results.append(result)
        print(f"{'Succes' if result else 'Echec'}: {test_name}")
    
    print("\n" + "=" * 50)
    success_count = sum(results)
    total_count = len(results)
    
    print(f"Resultats: {success_count}/{total_count} tests reussis")
    
    if success_count == total_count:
        print("Tous les tests passes avec succes!")
        return 0
    else:
        print("Certains tests ont echoue")
        return 1

if __name__ == "__main__":
    exit(main())
