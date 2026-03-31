-- Script d'initialisation pour la base de données PostgreSQL
-- Créé automatiquement au démarrage du conteneur

-- Créer la base de données si elle n'existe pas
-- (Cette commande est exécutée par le script d'entrypoint PostgreSQL)

-- Créer l'utilisateur netcheck avec les permissions appropriées
-- (Cette commande est également gérée par l'entrypoint PostgreSQL)

-- Se connecter à la base de données netcheck_db et créer les tables
-- Les tables seront créées automatiquement par SQLAlchemy via l'application Flask

-- Extension pour les UUID (utile pour de futures fonctionnalités)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Extension pour les fonctions de temps (pour les statistiques)
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Configuration du timezone
SET timezone = 'UTC';

-- Tables créées par SQLAlchemy :
-- - targets (id, name, address, target_type, is_active, created_at)
-- - monitoring_results (id, target_id, status, response_time, error_message, checked_at)

-- Index pour optimiser les performances
-- (Seront créés par SQLAlchemy si nécessaire)

COMMENT ON DATABASE netcheck_db IS 'Base de données pour Net-Check Dashboard - Projet L3 Réseaux';
