#!/usr/bin/env python3
"""
Version complète et stable du Net-Check Dashboard
Toutes les fonctionnalités sans les bugs complexes
"""

from flask import Flask, render_template_string, request, redirect, url_for, jsonify
import sqlite3
import os
from datetime import datetime, timedelta

# Créer l'application Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'complete-secret-key'

# Base de données SQLite simple
DATABASE = 'netcheck_complete.db'

def init_db():
    """Initialiser la base de données"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Table des cibles
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS targets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            target_type TEXT NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table des résultats
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS monitoring_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target_id INTEGER,
            status TEXT NOT NULL,
            response_time REAL,
            checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (target_id) REFERENCES targets (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    """Obtenir une connexion à la base de données"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def get_targets():
    """Récupérer toutes les cibles"""
    conn = get_db_connection()
    targets = conn.execute('SELECT * FROM targets ORDER BY created_at DESC').fetchall()
    conn.close()
    return targets

def get_target(target_id):
    """Récupérer une cible spécifique"""
    conn = get_db_connection()
    target = conn.execute('SELECT * FROM targets WHERE id = ?', (target_id,)).fetchone()
    conn.close()
    return target

def add_target(name, address, target_type):
    """Ajouter une nouvelle cible"""
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO targets (name, address, target_type) VALUES (?, ?, ?)',
        (name, address, target_type)
    )
    conn.commit()
    conn.close()

def add_monitoring_result(target_id, status, response_time):
    """Ajouter un résultat de monitoring"""
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO monitoring_results (target_id, status, response_time) VALUES (?, ?, ?)',
        (target_id, status, response_time)
    )
    conn.commit()
    conn.close()

def get_stats():
    """Calculer les statistiques"""
    conn = get_db_connection()
    
    # Total des cibles
    total_targets = conn.execute('SELECT COUNT(*) FROM targets').fetchone()[0]
    
    # Cibles actives
    active_targets = conn.execute('SELECT COUNT(*) FROM targets WHERE is_active = 1').fetchone()[0]
    
    # Derniers résultats
    recent_results = conn.execute(
        'SELECT * FROM monitoring_results ORDER BY checked_at DESC LIMIT 20'
    ).fetchall()
    
    # Calcul de l'uptime
    if recent_results:
        online_count = sum(1 for r in recent_results if r['status'] == 'online')
        global_uptime = (online_count / len(recent_results)) * 100
    else:
        global_uptime = 0
    
    conn.close()
    
    return {
        'total_targets': total_targets,
        'active_targets': active_targets,
        'recent_checks': len(recent_results),
        'global_uptime': round(global_uptime, 1)
    }

# Routes principales
@app.route('/')
def index():
    """Page principale du dashboard"""
    try:
        stats = get_stats()
        targets = get_targets()
        
        # Template HTML pour le dashboard
        dashboard_html = '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Net-Check Dashboard</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
            <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
            <style>
                body {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                }
                .dashboard-container {
                    background: rgba(255, 255, 255, 0.95);
                    border-radius: 20px;
                    box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                    backdrop-filter: blur(10px);
                    margin: 30px auto;
                    max-width: 1200px;
                    padding: 40px;
                }
                .stat-card {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    border-radius: 15px;
                    padding: 30px;
                    text-align: center;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                    transition: transform 0.3s ease;
                }
                .stat-card:hover {
                    transform: translateY(-5px);
                }
                .stat-number {
                    font-size: 3rem;
                    font-weight: bold;
                    margin: 10px 0;
                }
                .header-title {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    font-weight: bold;
                    font-size: 2.5rem;
                }
            </style>
        </head>
        <body>
            <div class="dashboard-container">
                <div class="text-center mb-5">
                    <h1 class="header-title">
                        <i class="fas fa-chart-line"></i> Net-Check Dashboard
                    </h1>
                    <p class="lead text-muted">Monitoring réseau professionnel</p>
                </div>

                <!-- Cartes de statistiques -->
                <div class="row mb-4">
                    <div class="col-md-3 mb-3">
                        <div class="stat-card">
                            <i class="fas fa-bullseye fa-2x mb-3"></i>
                            <div class="stat-number">''' + str(stats['total_targets']) + '''</div>
                            <div>Total des cibles</div>
                        </div>
                    </div>
                    <div class="col-md-3 mb-3">
                        <div class="stat-card">
                            <i class="fas fa-play-circle fa-2x mb-3"></i>
                            <div class="stat-number">''' + str(stats['active_targets']) + '''</div>
                            <div>Cibles actives</div>
                        </div>
                    </div>
                    <div class="col-md-3 mb-3">
                        <div class="stat-card">
                            <i class="fas fa-check-circle fa-2x mb-3"></i>
                            <div class="stat-number">''' + str(stats['recent_checks']) + '''</div>
                            <div>Checks récents</div>
                        </div>
                    </div>
                    <div class="col-md-3 mb-3">
                        <div class="stat-card">
                            <i class="fas fa-chart-pie fa-2x mb-3"></i>
                            <div class="stat-number">''' + str(stats['global_uptime']) + '''%</div>
                            <div>Disponibilité</div>
                        </div>
                    </div>
                </div>

                <!-- Liste des cibles -->
                <div class="row mb-4">
                    <div class="col-12">
                        <div class="card">
                            <div class="card-header">
                                <h5><i class="fas fa-list"></i> Cibles configurées</h5>
                            </div>
                            <div class="card-body">
                                <div class="row">
        '''
        
        # Ajouter les cibles
        for target in targets:
            status_icon = "🟢" if target['is_active'] else "🔴"
            dashboard_html += f'''
                                    <div class="col-md-4 mb-3">
                                        <div class="card">
                                            <div class="card-body">
                                                <h6 class="card-title">
                                                    {status_icon} {target['name']}
                                                </h6>
                                                <p class="card-text">
                                                    <small class="text-muted">{target['address']}</small><br>
                                                    <span class="badge bg-primary">{target['target_type']}</span>
                                                </p>
                                                <div class="btn-group" role="group">
                                                    <a href="/check/{target['id']}" class="btn btn-sm btn-outline-primary">
                                                        <i class="fas fa-sync"></i> Tester
                                                    </a>
                                                    <a href="/toggle/{target['id']}" class="btn btn-sm btn-outline-secondary">
                                                        <i class="fas fa-power-off"></i>
                                                    </a>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
            '''
        
        dashboard_html += '''
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Actions -->
                <div class="text-center mt-4">
                    <a href="/targets" class="btn btn-primary me-2">
                        <i class="fas fa-list"></i> Gérer les cibles
                    </a>
                    <a href="/targets/add" class="btn btn-success me-2">
                        <i class="fas fa-plus"></i> Ajouter une cible
                    </a>
                    <a href="/api-stats" class="btn btn-secondary me-2">
                        <i class="fas fa-chart-bar"></i> API Stats
                    </a>
                </div>

                <!-- Footer -->
                <div class="text-center mt-5 text-muted">
                    <small>
                        <i class="fas fa-heart text-danger"></i> 
                        Net-Check Dashboard - Monitoring réseau professionnel
                    </small>
                </div>
            </div>
        </body>
        </html>
        '''
        
        return dashboard_html
    
    except Exception as e:
        return f'<h1>Erreur: {str(e)}</h1>'

@app.route('/targets')
def targets():
    """Page de gestion des cibles"""
    try:
        targets = get_targets()
        
        targets_html = '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Gestion des cibles - Net-Check</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-4">
                <h1>🎯 Gestion des cibles</h1>
                <div class="row">
        '''
        
        for target in targets:
            status_badge = "bg-success" if target['is_active'] else "bg-secondary"
            targets_html += f'''
                    <div class="col-md-4 mb-3">
                        <div class="card">
                            <div class="card-body">
                                <h6 class="card-title">{target['name']}</h6>
                                <p class="card-text">
                                    <small class="text-muted">{target['address']}</small><br>
                                    <span class="badge {status_badge}">{target['target_type']}</span>
                                </p>
                                <div class="btn-group" role="group">
                                    <a href="/check/{target['id']}" class="btn btn-sm btn-outline-primary">
                                        <i class="fas fa-sync"></i> Tester
                                    </a>
                                    <a href="/toggle/{target['id']}" class="btn btn-sm btn-outline-secondary">
                                        <i class="fas fa-power-off"></i>
                                    </a>
                                </div>
                            </div>
                        </div>
                    </div>
            '''
        
        targets_html += '''
                </div>
                <div class="mt-3">
                    <a href="/" class="btn btn-primary">🏠 Retour au dashboard</a>
                    <a href="/targets/add" class="btn btn-success">➕ Ajouter une cible</a>
                </div>
            </div>
        </body>
        </html>
        '''
        
        return targets_html
    
    except Exception as e:
        return f'<h1>Erreur: {str(e)}</h1>'

@app.route('/targets/add', methods=['GET', 'POST'])
def add_target():
    """Ajouter une nouvelle cible"""
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            address = request.form.get('address')
            target_type = request.form.get('type')
            
            if name and address and target_type:
                add_target(name, address, target_type)
                return '''
                <!DOCTYPE html>
                <html>
                <head>
                    <title>Succès - Net-Check</title>
                    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
                </head>
                <body>
                    <div class="container mt-4">
                        <div class="alert alert-success">
                            <h4>✅ Succès !</h4>
                            <p>Cible "{}" ajoutée avec succès !</p>
                            <a href="/targets" class="btn btn-primary">Voir les cibles</a>
                            <a href="/" class="btn btn-secondary">Dashboard</a>
                        </div>
                    </div>
                </body>
                </html>
                '''.format(name)
            else:
                return "Tous les champs sont obligatoires", 400
        except Exception as e:
            return f"Erreur: {str(e)}", 500
    
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ajouter une cible - Net-Check</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h1>➕ Ajouter une cible</h1>
            <div class="row">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-body">
                            <form method="POST">
                                <div class="mb-3">
                                    <label class="form-label">Nom de la cible</label>
                                    <input type="text" name="name" class="form-control" placeholder="Ex: Mon serveur web" required>
                                </div>
                                <div class="mb-3">
                                    <label class="form-label">Type</label>
                                    <select name="type" class="form-select">
                                        <option value="url">URL (site web)</option>
                                        <option value="ip">Adresse IP</option>
                                    </select>
                                </div>
                                <div class="mb-3">
                                    <label class="form-label">Adresse</label>
                                    <input type="text" name="address" class="form-control" placeholder="Ex: google.com ou 8.8.8.8" required>
                                </div>
                                <button type="submit" class="btn btn-success">➕ Ajouter la cible</button>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
            <div class="mt-3">
                <a href="/targets" class="btn btn-secondary">🔙 Retour</a>
                <a href="/" class="btn btn-primary">🏠 Dashboard</a>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/check/<int:target_id>')
def check_target(target_id):
    """Effectuer un test sur une cible"""
    try:
        import time
        import random
        
        # Simulation de test (remplacez par vrai monitoring)
        start_time = time.time()
        
        # Simulation de réponse (remplacez par ping/HTTP réel)
        time.sleep(0.1)  # Simulation de latence
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # en ms
        status = "online" if random.random() > 0.2 else "offline"  # 80% de succès
        
        # Ajouter le résultat
        add_monitoring_result(target_id, status, response_time)
        
        return jsonify({
            'target_id': target_id,
            'status': status,
            'response_time': round(response_time, 2),
            'checked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'error': None if status == 'online' else 'Host unreachable'
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/toggle/<int:target_id>')
def toggle_target(target_id):
    """Activer/Désactiver une cible"""
    try:
        conn = get_db_connection()
        target = conn.execute('SELECT * FROM targets WHERE id = ?', (target_id,)).fetchone()
        
        if target:
            new_status = not target['is_active']
            conn.execute('UPDATE targets SET is_active = ? WHERE id = ?', (new_status, target_id))
            conn.commit()
        
        conn.close()
        return redirect('/targets')
    
    except Exception as e:
        return f"Erreur: {str(e)}", 500

@app.route('/api-stats')
def api_stats():
    """API pour les statistiques"""
    try:
        stats = get_stats()
        stats['status'] = 'success'
        return jsonify(stats)
    
    except Exception as e:
        return jsonify({
            'total_targets': 0,
            'active_targets': 0,
            'global_uptime': 0,
            'recent_checks': 0,
            'status': 'error',
            'error': str(e)
        })

if __name__ == '__main__':
    # Initialiser la base de données
    init_db()
    
    # Ajouter quelques cibles de démo si la base est vide
    conn = get_db_connection()
    count = conn.execute('SELECT COUNT(*) FROM targets').fetchone()[0]
    if count == 0:
        # Cibles de démonstration
        demo_targets = [
            ('Google', 'google.com', 'url'),
            ('GitHub', 'github.com', 'url'),
            ('Stack Overflow', 'stackoverflow.com', 'url')
        ]
        
        for name, address, target_type in demo_targets:
            conn.execute(
                'INSERT INTO targets (name, address, target_type) VALUES (?, ?, ?)',
                (name, address, target_type)
            )
        
        conn.commit()
    
    conn.close()
    
    print("🚀 Démarrage de Net-Check Dashboard (version complète)...")
    print("📍 URL: http://localhost:5000")
    print("📊 API: http://localhost:5000/api-stats")
    print("🎯 Gestion: http://localhost:5000/targets")
    print("➕ Ajout: http://localhost:5000/targets/add")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
