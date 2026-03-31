# Net-Check Dashboard

🚀 **Application de monitoring réseau distribuée** - Projet L3 Réseaux et Informatique

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![Docker](https://img.shields.io/badge/docker-ready-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.3+-red.svg)

## 📋 Description

Net-Check Dashboard est une application web originale de monitoring réseau qui permet de surveiller en temps réel la disponibilité et la latence de divers services (IPs, URLs). L'application met en œuvre les concepts réseaux et la conteneurisation demandés dans le cadre de l'examen de Licence 3 Réseaux et Informatique.

### 🎯 Objectifs pédagogiques

- **Réseautage** : Communication entre services via réseau Docker
- **Monitoring** : Tests de latence (ping) et disponibilité
- **Conteneurisation** : Architecture microservices avec Docker
- **Base de données** : Persistance des données avec PostgreSQL
- **CI/CD** : Pipeline d'intégration et déploiement continu

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Navigateur    │    │   Flask App     │    │  PostgreSQL     │
│   (Client)      │◄──►│   (Container)   │◄──►│   (Container)   │
│   Port 5000     │    │   172.20.0.20   │    │   172.20.0.10   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │  Nginx Proxy   │
                       │   (Container)   │
                       │   172.20.0.30   │
                       └─────────────────┘
```

### 🔧 Composants techniques

- **Backend** : Flask 2.3+ avec SQLAlchemy
- **Frontend** : Templates Jinja2 avec Bootstrap 5
- **Base de données** : PostgreSQL 15
- **Conteneurisation** : Docker + Docker Compose
- **Réseau** : Réseau Docker dédié (172.20.0.0/16)
- **Monitoring** : Tests ping/HTTP avec ping3 et requests
- **CI/CD** : GitHub Actions

## 📁 Structure du projet

```
netcheck-dashboard/
├── app/                    # Application Flask
│   ├── __init__.py        # Initialisation Flask + DB
│   ├── models.py          # Modèles SQLAlchemy
│   ├── routes.py          # Routes HTTP
│   └── monitoring.py      # Logique de monitoring
├── templates/              # Templates Jinja2
│   ├── base.html          # Template de base
│   ├── dashboard.html     # Dashboard principal
│   ├── targets.html       # Gestion des cibles
│   ├── add_target.html    # Ajout de cible
│   ├── 404.html           # Erreur 404
│   └── 500.html           # Erreur 500
├── static/                 # Fichiers statiques
│   ├── css/               # Styles CSS
│   └── js/                # JavaScript
├── config/                 # Fichiers de configuration
│   ├── init.sql           # Initialisation BDD
│   ├── nginx.conf         # Configuration Nginx
│   └── prometheus.yml     # Configuration Prometheus
├── .github/workflows/      # CI/CD GitHub Actions
│   └── main.yml           # Pipeline principal
├── requirements.txt        # Dépendances Python
├── Dockerfile             # Image Docker production
├── Dockerfile.dev         # Image Docker développement
├── docker-compose.yml     # Orchestration production
├── docker-compose.dev.yml # Orchestration développement
├── run.py                 # Point d'entrée
├── .env                   # Variables d'environnement
└── README.md              # Documentation
```

## 🚀 Installation et Démarrage

### Prérequis

- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+ (pour développement local)
- PostgreSQL 15+ (pour développement local)

### 🐳 Démarrage rapide avec Docker

1. **Cloner le projet**
   ```bash
   git clone <repository-url>
   cd netcheck-dashboard
   ```

2. **Configurer les variables d'environnement**
   ```bash
   cp .env.example .env
   # Éditer .env avec vos configurations
   ```

3. **Démarrer les services**
   ```bash
   # Production
   docker-compose up -d
   
   # Développement (avec hot-reload)
   docker-compose -f docker-compose.dev.yml up --build
   ```

4. **Accéder à l'application**
   - Dashboard : http://localhost:5000
   - API Stats : http://localhost:5000/api/stats
   - PostgreSQL : localhost:5432

### 💻 Développement local

1. **Environnement virtuel**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # ou
   venv\Scripts\activate     # Windows
   ```

2. **Installation des dépendances**
   ```bash
   pip install -r requirements.txt
   ```

3. **Base de données PostgreSQL**
   ```bash
   # Avec Docker
   docker run -d --name postgres-dev \
     -e POSTGRES_DB=netcheck_db \
     -e POSTGRES_USER=netcheck \
     -e POSTGRES_PASSWORD=password \
     -p 5432:5432 postgres:15-alpine
   ```

4. **Démarrer l'application**
   ```bash
   python run.py
   ```

## 📖 Utilisation

### Dashboard principal

Le dashboard affiche en temps réel :
- **Statistiques générales** : Nombre de cibles, taux de disponibilité
- **État des cibles** : Statut online/offline, temps de réponse
- **Uptime 24h** : Pourcentage de disponibilité
- **Actions manuelles** : Lancer des tests à la demande

### Gestion des cibles

1. **Ajouter une cible**
   - Type IP : Test PING (ex: 8.8.8.8)
   - Type URL : Test HTTP (ex: google.com)

2. **Monitoring automatique**
   - Vérifications toutes les 60 secondes
   - Historique des résultats
   - Alertes de disponibilité

3. **API REST**
   ```bash
   # Statistiques générales
   curl http://localhost:5000/api/stats
   
   # Vérifier une cible spécifique
   curl http://localhost:5000/check/1
   
   # Vérifier toutes les cibles
   curl http://localhost:5000/check_all
   ```

## 🔧 Configuration

### Variables d'environnement

```bash
# Base de données
DATABASE_URL=postgresql://netcheck:password@db:5432/netcheck_db
DB_HOST=db
DB_PORT=5432
DB_NAME=netcheck_db
DB_USER=netcheck
DB_PASSWORD=password

# Flask
FLASK_ENV=production
SECRET_KEY=votre-cle-secrete-ici

# Monitoring
CHECK_INTERVAL=60    # Secondes entre les vérifications
TIMEOUT=5           # Timeout des tests en secondes
```

### Configuration réseau Docker

L'application utilise un réseau Docker dédié :
- **Réseau** : `netcheck-network` (172.20.0.0/16)
- **Flask** : 172.20.0.20:5000
- **PostgreSQL** : 172.20.0.10:5432
- **Nginx** : 172.20.0.30:80/443

## 🧪 Tests

### Tests unitaires
```bash
# Installation des dépendances de test
pip install pytest pytest-cov

# Lancer les tests
pytest tests/ -v --cov=app

# Rapport de couverture
pytest --cov=app --cov-report=html
```

### Tests de charge
```bash
# Avec Apache Bench
ab -n 1000 -c 10 http://localhost:5000/

# Avec curl
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:5000/api/stats
```

## 🔄 CI/CD

Le pipeline GitHub Actions inclut :

1. **Tests** : Validation du code, tests unitaires, couverture
2. **Build** : Construction multi-architecture de l'image Docker
3. **Sécurité** : Analyse Trivy, SBOM generation
4. **Déploiement** : Staging (develop) → Production (main)
5. **Notifications** : Slack, email

### Secrets GitHub requis

- `DOCKER_USERNAME` : Compte Docker Hub
- `DOCKER_PASSWORD` : Token Docker Hub
- `SLACK_WEBHOOK` : Webhook Slack (optionnel)

## 📊 Monitoring et Logging

### Logs des conteneurs
```bash
# Logs de l'application Flask
docker-compose logs -f web

# Logs de PostgreSQL
docker-compose logs -f db

# Logs de tous les services
docker-compose logs -f
```

### Métriques Prometheus
```bash
# Accès à Prometheus
http://localhost:9090

# Métriques disponibles
- netcheck_targets_total
- netcheck_checks_duration
- netcheck_uptime_percentage
```

## 🔒 Sécurité

### Bonnes pratiques implémentées

- **Utilisateur non-root** dans les conteneurs
- **Variables d'environnement** pour les secrets
- **Health checks** pour tous les services
- **Network isolation** avec réseau dédié
- **Resource limits** pour éviter les abus
- **HTTPS** avec Nginx (production)

### Hardening recommandé

- Changer les mots de passe par défaut
- Utiliser des secrets Docker/Kubernetes
- Activer le logging centralisé
- Configurer des alertes de sécurité
- Mettre à jour régulièrement les dépendances

## 🚨 Dépannage

### Problèmes courants

1. **Base de données inaccessible**
   ```bash
   # Vérifier le conteneur PostgreSQL
   docker-compose ps db
   
   # Logs de PostgreSQL
   docker-compose logs db
   ```

2. **Application ne démarre pas**
   ```bash
   # Vérifier les logs
   docker-compose logs web
   
   # Recréer les conteneurs
   docker-compose down && docker-compose up --build
   ```

3. **Problèmes réseau**
   ```bash
   # Vérifier la connectivité
   docker network ls
   docker network inspect netcheck-dashboard_netcheck-network
   
   # Test depuis le conteneur Flask
   docker-compose exec web ping db
   ```

### Performance

- **Optimisation PostgreSQL** : `shared_buffers`, `effective_cache_size`
- **Scaling Flask** : Augmenter les workers Gunicorn
- **Frontend** : CDN, compression Gzip
- **Monitoring** : APM (New Relic, DataDog)

## 🤝 Contribution

1. Fork du projet
2. Branche de fonctionnalité : `git checkout -b feature/nouvelle-fonction`
3. Commit : `git commit -am 'Ajout nouvelle fonctionnalité'`
4. Push : `git push origin feature/nouvelle-fonction`
5. Pull Request

## 📄 Licence

Ce projet est sous licence MIT - voir le fichier [LICENSE](LICENSE) pour les détails.

## 🙏 Remerciements

- **Flask** : Framework web microservice
- **PostgreSQL** : Base de données relationnelle robuste
- **Docker** : Plateforme de conteneurisation
- **Bootstrap** : Framework CSS responsive
- **Chart.js** : Bibliothèque de graphiques

---

**Auteur** : Étudiant L3 Réseaux et Informatique  
**Année** : 2024  
**Projet** : Examen DevNet et Cloud Native
