@echo off
REM Script de démarrage pour Net-Check Dashboard (Windows)

echo 🚀 Démarrage de Net-Check Dashboard...

REM Vérifier si Docker est installé
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker n'est pas installé. Veuillez installer Docker Desktop d'abord.
    pause
    exit /b 1
)

REM Arrêter les conteneurs existants
echo 🛑 Arrêt des conteneurs existants...
docker-compose down 2>nul

REM Construire et démarrer les services
echo 🔨 Construction et démarrage des services...
docker-compose up --build -d

REM Attendre que les services soient prêts
echo ⏳ Attente du démarrage des services...
timeout /t 10 /nobreak >nul

REM Vérifier l'état des services
echo 📊 État des services:
docker-compose ps

REM Afficher les URLs d'accès
echo.
echo ✅ Net-Check Dashboard est démarré!
echo.
echo 🌐 Accès à l'application:
echo    Dashboard: http://localhost:5000
echo    API Stats: http://localhost:5000/api/stats
echo.
echo 🗄️  Base de données PostgreSQL:
echo    Host: localhost
echo    Port: 5432
echo    Database: netcheck_db
echo    User: netcheck
echo    Password: password
echo.
echo 📊 Monitoring Prometheus (optionnel):
echo    URL: http://localhost:9090
echo.
echo 🔧 Pour voir les logs:
echo    docker-compose logs -f web
echo.
echo 🛑 Pour arrêter:
echo    docker-compose down
echo.
pause
