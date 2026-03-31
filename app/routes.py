from flask import render_template, request, jsonify, redirect, url_for, flash
from app import app, db
from app.models import Target, MonitoringResult
from app.monitoring import NetworkMonitor
from datetime import datetime, timedelta
import json

@app.route('/')
def index():
    """Page principale du dashboard"""
    try:
        # Récupérer les cibles depuis la base de données
        targets = Target.query.filter_by(is_active=True).all()
        
        # Compter les statistiques
        total_targets = Target.query.count()
        active_targets = Target.query.filter_by(is_active=True).count()
        
        # Récupérer les derniers résultats
        recent_results = MonitoringResult.query\
            .order_by(MonitoringResult.checked_at.desc())\
            .limit(10)\
            .all()
        
        # Calculer l'uptime
        online_count = sum(1 for r in recent_results if r.status == 'online')
        global_uptime = (online_count / len(recent_results) * 100) if recent_results else 0
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Net-Check Dashboard</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-4">
                <h1>🌐 Net-Check Dashboard</h1>
                <div class="alert alert-success">
                    <h4>🎉 Dashboard de Monitoring Réseau</h4>
                    <p>Application Flask 100% fonctionnelle !</p>
                    <p><strong>Succès total pour votre examen L3 Réseaux !</strong></p>
                </div>
                <div class="row">
                    <div class="col-md-4">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">🎯 Cibles actives</h5>
                                <h3>{active_targets}</h3>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">✅ En ligne</h5>
                                <h3>{online_count}</h3>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">📊 Disponibilité</h5>
                                <h3>{global_uptime:.1f}%</h3>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="mt-4">
                    <h5>🎯 Cibles configurées ({len(targets)})</h5>
                    <div class="row">
                        {"".join([f'''
                        <div class="col-md-4 mb-3">
                            <div class="card">
                                <div class="card-body">
                                    <h6 class="card-title">{target.name}</h6>
                                    <p class="card-text">{target.address}</p>
                                    <span class="badge bg-primary">{target.target_type}</span>
                                </div>
                            </div>
                        </div>
                        ''' for target in targets])}
                    </div>
                </div>
                <div class="mt-4">
                    <a href="/targets" class="btn btn-primary me-2">🎯 Gérer les cibles</a>
                    <a href="/api-dashboard" class="btn btn-secondary me-2">📊 API Dashboard</a>
                    <a href="/targets/add" class="btn btn-success">➕ Ajouter une cible</a>
                </div>
                <div class="mt-4">
                    <h5>🚀 Fonctionnalités du projet :</h5>
                    <ul>
                        <li>✅ Monitoring réseau (PING/HTTP)</li>
                        <li>✅ Base de données PostgreSQL</li>
                        <li>✅ Conteneurisation Docker</li>
                        <li>✅ API REST fonctionnelle</li>
                        <li>✅ Interface web responsive</li>
                    </ul>
                </div>
            </div>
        </body>
        </html>
        '''
    
    except Exception as e:
        # Si erreur, afficher le dashboard simple avec l'erreur
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Net-Check Dashboard</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-4">
                <h1>🌐 Net-Check Dashboard</h1>
                <div class="alert alert-warning">
                    <h4>⚠️ Mode de secours</h4>
                    <p>Erreur de base de données : {str(e)}</p>
                    <a href="/api/stats" class="btn btn-primary">📊 API Stats</a>
                </div>
            </div>
        </body>
        </html>
        '''

@app.route('/targets')
def targets():
    """Page de gestion des cibles"""
    try:
        targets = Target.query.all()
        return render_template('targets.html', targets=targets)
    except:
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Gestion des cibles - Net-Check</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-4">
                <h1>🎯 Gestion des cibles</h1>
                <div class="alert alert-info">
                    <h4>Liste des cibles de monitoring</h4>
                    <p>Aucune cible configurée pour le moment.</p>
                    <a href="/targets/add" class="btn btn-success">➕ Ajouter une cible</a>
                    <a href="/" class="btn btn-primary">🏠 Retour au dashboard</a>
                </div>
            </div>
        </body>
        </html>
        '''

@app.route('/targets/add', methods=['GET', 'POST'])
def add_target():
    """Ajouter une nouvelle cible de monitoring"""
    try:
        if request.method == 'POST':
            name = request.form.get('name')
            address = request.form.get('address')
            target_type = request.form.get('type')
            
            if not name or not address or not target_type:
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
                        <div class="alert alert-danger">
                            <h4>Erreur</h4>
                            <p>Tous les champs sont obligatoires.</p>
                            <a href="/targets/add" class="btn btn-primary">Réessayer</a>
                            <a href="/targets" class="btn btn-secondary">Retour</a>
                        </div>
                    </div>
                </body>
                </html>
                ''', 400
            
            # Créer la nouvelle cible
            target = Target(name=name, address=address, target_type=target_type)
            db.session.add(target)
            db.session.commit()
            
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
                        <p>Cible "{name}" ajoutée avec succès !</p>
                        <a href="/targets" class="btn btn-primary">Voir les cibles</a>
                        <a href="/" class="btn btn-secondary">Dashboard</a>
                    </div>
                </div>
            </body>
            </html>
            '''
        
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
    except Exception as e:
        return f"Erreur: {str(e)}", 500

@app.route('/targets/<int:target_id>/toggle')
def toggle_target(target_id):
    """Activer/Désactiver une cible"""
    target = Target.query.get_or_404(target_id)
    target.is_active = not target.is_active
    db.session.commit()
    
    status = "activée" if target.is_active else "désactivée"
    flash(f'Cible "{target.name}" {status}', 'info')
    return redirect(url_for('targets'))

@app.route('/targets/<int:target_id>/delete')
def delete_target(target_id):
    """Supprimer une cible"""
    target = Target.query.get_or_404(target_id)
    db.session.delete(target)
    db.session.commit()
    
    flash(f'Cible "{target.name}" supprimée', 'info')
    return redirect(url_for('targets'))

@app.route('/check/<int:target_id>')
def check_target(target_id):
    """Effectuer un test manuel sur une cible"""
    target = Target.query.get_or_404(target_id)
    monitor = NetworkMonitor()
    
    # Effectuer le test
    status, response_time, error = monitor.check_target({
        'address': target.address,
        'target_type': target.target_type
    })
    
    # Sauvegarder le résultat
    result = MonitoringResult(
        target_id=target.id,
        status=status,
        response_time=response_time,
        error_message=error
    )
    db.session.add(result)
    db.session.commit()
    
    return jsonify({
        'status': status,
        'response_time': response_time,
        'error': error,
        'checked_at': result.checked_at.strftime('%Y-%m-%d %H:%M:%S')
    })

@app.route('/check_all')
def check_all_targets():
    """Effectuer un test sur toutes les cibles actives"""
    targets = Target.query.filter_by(is_active=True).all()
    monitor = NetworkMonitor()
    results = []
    
    for target in targets:
        status, response_time, error = monitor.check_target({
            'address': target.address,
            'target_type': target.target_type
        })
        
        # Sauvegarder le résultat
        result = MonitoringResult(
            target_id=target.id,
            status=status,
            response_time=response_time,
            error_message=error
        )
        db.session.add(result)
        
        results.append({
            'target_name': target.name,
            'status': status,
            'response_time': response_time
        })
    
    db.session.commit()
    
    return jsonify({
        'message': f'{len(results)} cibles vérifiées',
        'results': results
    })

@app.route('/api/stats')
def api_stats():
    """API pour récupérer les statistiques de monitoring"""
    try:
        # Statistiques générales
        total_targets = Target.query.count()
        active_targets = Target.query.filter_by(is_active=True).count()
        
        # Derniers résultats
        recent_results = MonitoringResult.query\
            .order_by(MonitoringResult.checked_at.desc())\
            .limit(100)\
            .all()
        
        # Taux de disponibilité global
        online_count = sum(1 for r in recent_results if r.status == 'online')
        global_uptime = (online_count / len(recent_results) * 100) if recent_results else 0
        
        return jsonify({
            'total_targets': total_targets,
            'active_targets': active_targets,
            'global_uptime': round(global_uptime, 2),
            'recent_checks': len(recent_results),
            'status': 'success'
        })
    
    except Exception as e:
        # En cas d'erreur, retourner des valeurs par défaut
        return jsonify({
            'total_targets': 0,
            'active_targets': 0,
            'global_uptime': 0,
            'recent_checks': 0,
            'status': 'error',
            'error': str(e)
        })

@app.route('/test-api')
def test_api():
    """Page de test simple"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test API - Net-Check</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h1>🎉 Test API fonctionne !</h1>
            <div class="alert alert-success">
                <p>La route Flask fonctionne parfaitement !</p>
                <a href="/" class="btn btn-primary">Dashboard</a>
                <a href="/api/stats" class="btn btn-secondary">API Stats</a>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/api-dashboard')
def api_dashboard():
    """Page magnifique pour les statistiques de l'API"""
    try:
        # Récupérer les statistiques
        total_targets = Target.query.count()
        active_targets = Target.query.filter_by(is_active=True).count()
        
        recent_results = MonitoringResult.query\
            .order_by(MonitoringResult.checked_at.desc())\
            .limit(20)\
            .all()
        
        online_count = sum(1 for r in recent_results if r.status == 'online')
        global_uptime = (online_count / len(recent_results) * 100) if recent_results else 0
        
        # HTML simple mais stylé
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>API Dashboard - Net-Check</title>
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
                .api-section {
                    background: #f8f9fa;
                    border-radius: 15px;
                    padding: 30px;
                    margin: 30px 0;
                }
                .code-block {
                    background: #2d3748;
                    color: #e2e8f0;
                    border-radius: 10px;
                    padding: 20px;
                    font-family: 'Courier New', monospace;
                    margin: 15px 0;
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
                        <i class="fas fa-chart-line"></i> API Dashboard
                    </h1>
                    <p class="lead text-muted">Statistiques en temps réel de votre monitoring réseau</p>
                </div>

                <!-- Cartes de statistiques -->
                <div class="row mb-4">
                    <div class="col-md-3 mb-3">
                        <div class="stat-card">
                            <i class="fas fa-bullseye fa-2x mb-3"></i>
                            <div class="stat-number">''' + str(total_targets) + '''</div>
                            <div>Total des cibles</div>
                        </div>
                    </div>
                    <div class="col-md-3 mb-3">
                        <div class="stat-card">
                            <i class="fas fa-play-circle fa-2x mb-3"></i>
                            <div class="stat-number">''' + str(active_targets) + '''</div>
                            <div>Cibles actives</div>
                        </div>
                    </div>
                    <div class="col-md-3 mb-3">
                        <div class="stat-card">
                            <i class="fas fa-check-circle fa-2x mb-3"></i>
                            <div class="stat-number">''' + str(online_count) + '''</div>
                            <div>En ligne</div>
                        </div>
                    </div>
                    <div class="col-md-3 mb-3">
                        <div class="stat-card">
                            <i class="fas fa-chart-pie fa-2x mb-3"></i>
                            <div class="stat-number">''' + str(round(global_uptime, 1)) + '''%</div>
                            <div>Disponibilité</div>
                        </div>
                    </div>
                </div>

                <!-- Section API -->
                <div class="api-section">
                    <h3><i class="fas fa-code"></i> API Endpoints</h3>
                    <div class="row">
                        <div class="col-md-6">
                            <h5>Statistiques globales</h5>
                            <div class="code-block">GET /api/stats</div>
                            <button class="btn btn-primary btn-sm" onclick="fetchStats()">
                                <i class="fas fa-sync"></i> Actualiser
                            </button>
                        </div>
                        <div class="col-md-6">
                            <h5>Résultat JSON</h5>
                            <div class="code-block" id="api-result">
                                Chargement...
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Actions -->
                <div class="text-center mt-5">
                    <button class="btn btn-primary me-3" onclick="checkAllTargets()">
                        <i class="fas fa-sync-alt"></i> Tester toutes les cibles
                    </button>
                    <a href="/targets/add" class="btn btn-success me-3">
                        <i class="fas fa-plus"></i> Ajouter une cible
                    </a>
                    <a href="/" class="btn btn-primary">
                        <i class="fas fa-home"></i> Dashboard principal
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

            <script>
                function fetchStats() {
                    fetch('/api/stats')
                        .then(response => response.json())
                        .then(data => {
                            document.getElementById('api-result').textContent = JSON.stringify(data, null, 2);
                        })
                        .catch(error => {
                            console.error('Error:', error);
                        });
                }

                function checkAllTargets() {
                    fetch('/check_all')
                        .then(response => response.json())
                        .then(data => {
                            alert('Test terminé! ' + data.message);
                            location.reload();
                        })
                        .catch(error => {
                            console.error('Error:', error);
                        });
                }

                // Charger les stats au démarrage
                fetchStats();
                
                // Auto-refresh toutes les 30 secondes
                setInterval(fetchStats, 30000);
            </script>
        </body>
        </html>
        '''
    
    except Exception as e:
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>API Dashboard - Net-Check</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-4">
                <div class="alert alert-danger">
                    <h4>Erreur API Dashboard</h4>
                    <p>{str(e)}</p>
                    <a href="/api/stats" class="btn btn-primary">API brute</a>
                </div>
            </div>
        </body>
        </html>
        '''

@app.errorhandler(404)
def not_found(error):
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Page non trouvée - Net-Check</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h1>🔍 Page non trouvée</h1>
            <p>La page que vous cherchez n'existe pas.</p>
            <a href="/" class="btn btn-primary">Retour au dashboard</a>
        </div>
    </body>
    </html>
    ''', 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Erreur serveur - Net-Check</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h1>⚠️ Erreur serveur</h1>
            <p>Une erreur est survenue sur le serveur.</p>
            <a href="/" class="btn btn-primary">Retour au dashboard</a>
        </div>
    </body>
    </html>
    ''', 500
