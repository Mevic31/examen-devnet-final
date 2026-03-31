#!/bin/bash
# Script de démarrage pour Net-Check Dashboard

echo "🚀 Démarrage de Net-Check Dashboard..."

# Vérifier si Docker est installé
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé. Veuillez installer Docker d'abord."
    exit 1
fi

# Vérifier si docker-compose est disponible
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose n'est pas installé. Veuillez installer Docker Compose d'abord."
    exit 1
fi

# Arrêter les conteneurs existants
echo "🛑 Arrêt des conteneurs existants..."
docker-compose down 2>/dev/null || docker compose down 2>/dev/null

# Construire et démarrer les services
echo "🔨 Construction et démarrage des services..."
docker-compose up --build -d

# Attendre que les services soient prêts
echo "⏳ Attente du démarrage des services..."
sleep 10

# Vérifier l'état des services
echo "📊 État des services:"
docker-compose ps

# Afficher les URLs d'accès
echo ""
echo "✅ Net-Check Dashboard est démarré!"
echo ""
echo "🌐 Accès à l'application:"
echo "   Dashboard: http://localhost:5000"
echo "   API Stats: http://localhost:5000/api/stats"
echo ""
echo "🗄️  Base de données PostgreSQL:"
echo "   Host: localhost"
echo "   Port: 5432"
echo "   Database: netcheck_db"
echo "   User: netcheck"
echo "   Password: password"
echo ""
echo "📊 Monitoring Prometheus (optionnel):"
echo "   URL: http://localhost:9090"
echo ""
echo "🔧 Pour voir les logs:"
echo "   docker-compose logs -f web"
echo ""
echo "🛑 Pour arrêter:"
echo "   docker-compose down"
