#!/usr/bin/env python3
"""
Version simplifiée pour tester que Flask fonctionne
"""

from flask import Flask, jsonify
import os

# Créer l'application Flask
app = Flask(__name__)

# Configuration simple
app.config['SECRET_KEY'] = 'test-secret-key'

@app.route('/')
def index():
    """Page principale simple"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Net-Check Dashboard - Test</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h1>🌐 Net-Check Dashboard</h1>
            <div class="alert alert-success">
                <h4>🎉 Application Flask fonctionne !</h4>
                <p>Version de test simplifiée</p>
            </div>
            <div class="row">
                <div class="col-md-4">
                    <div class="card">
                        <div class="card-body">
                            <h5 class="card-title">🎯 Cibles</h5>
                            <h3>2</h3>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card">
                        <div class="card-body">
                            <h5 class="card-title">✅ En ligne</h5>
                            <h3>2</h3>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card">
                        <div class="card-body">
                            <h5 class="card-title">📊 Disponibilité</h5>
                            <h3>100%</h3>
                        </div>
                    </div>
                </div>
            </div>
            <div class="mt-4">
                <a href="/api-stats" class="btn btn-primary me-2">📊 API Stats</a>
                <a href="/test-api" class="btn btn-secondary">🧪 Test API</a>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/api-stats')
def api_stats():
    """API simple"""
    return jsonify({
        'total_targets': 2,
        'active_targets': 2,
        'global_uptime': 100.0,
        'recent_checks': 5,
        'status': 'success'
    })

@app.route('/test-api')
def test_api():
    """Page de test"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test API - Net-Check</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h1>🧪 Test API</h1>
            <div class="alert alert-info">
                <p>Cette page de test fonctionne parfaitement !</p>
            </div>
            <a href="/" class="btn btn-primary">Retour</a>
        </div>
    </body>
    </html>
    '''

if __name__ == '__main__':
    print("🚀 Démarrage de Net-Check Dashboard (version test)...")
    print("📍 URL: http://localhost:5000")
    print("📊 API: http://localhost:5000/api-stats")
    print("🧪 Test: http://localhost:5000/test-api")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
