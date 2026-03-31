#!/usr/bin/env python3
"""
Version finale du Net-Check Dashboard qui utilise les templates
Toutes les fonctionnalités avec les vrais templates Jinja2
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, get_flashed_messages
import sqlite3
import os
from datetime import datetime, timedelta

# Créer l'application Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'final-secret-key'

# Base de données SQLite simple
DATABASE = 'netcheck_final.db'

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
        return render_template('dashboard_final.html', stats=stats, targets=targets)
    except Exception as e:
        return f'<h1>Erreur: {str(e)}</h1>'

@app.route('/targets')
def targets():
    """Page de gestion des cibles"""
    try:
        targets = get_targets()
        return render_template('targets_final.html', targets=targets)
    except Exception as e:
        return f'<h1>Erreur: {str(e)}</h1>'

@app.route('/targets/add', methods=['GET', 'POST'])
def add_target_route():
    """Ajouter une nouvelle cible"""
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            address = request.form.get('address')
            target_type = request.form.get('type')
            
            if name and address and target_type:
                add_target(name, address, target_type)
                flash(f'Cible "{name}" ajoutée avec succès !', 'success')
                return redirect(url_for('targets'))
            else:
                flash('Tous les champs sont obligatoires', 'error')
        except Exception as e:
            flash(f'Erreur: {str(e)}', 'error')
    
    return render_template('add_target_final.html')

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
        return redirect(url_for('targets'))
    
    except Exception as e:
        return f"Erreur: {str(e)}", 500

@app.route('/delete/<int:target_id>')
def delete_target(target_id):
    """Supprimer une cible"""
    try:
        conn = get_db_connection()
        conn.execute('DELETE FROM monitoring_results WHERE target_id = ?', (target_id,))
        conn.execute('DELETE FROM targets WHERE id = ?', (target_id,))
        conn.commit()
        conn.close()
        flash('Cible supprimée avec succès', 'success')
        return redirect(url_for('targets'))
    
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return redirect(url_for('targets'))

@app.route('/check_all')
def check_all():
    """Effectuer un test sur toutes les cibles"""
    try:
        targets = get_targets()
        results = []
        
        for target in targets:
            if target['is_active']:
                # Simulation de test
                import time
                import random
                
                start_time = time.time()
                time.sleep(0.05)  # Simulation rapide
                end_time = time.time()
                
                response_time = (end_time - start_time) * 1000
                status = "online" if random.random() > 0.15 else "offline"
                
                add_monitoring_result(target['id'], status, response_time)
                
                results.append({
                    'target_id': target['id'],
                    'name': target['name'],
                    'status': status,
                    'response_time': round(response_time, 2)
                })
        
        return jsonify({
            'message': f'{len(results)} cibles vérifiées',
            'results': results
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': 'Erreur lors de la vérification'
        }), 500

@app.route('/delete/<int:target_id>')
def delete_target(target_id):
    """Supprimer une cible"""
    try:
        conn = get_db_connection()
        conn.execute('DELETE FROM monitoring_results WHERE target_id = ?', (target_id,))
        conn.execute('DELETE FROM targets WHERE id = ?', (target_id,))
        conn.commit()
        conn.close()
        flash('Cible supprimée avec succès', 'success')
        return redirect(url_for('targets'))
    
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return redirect(url_for('targets'))

@app.route('/check_all')
def check_all():
    """Effectuer un test sur toutes les cibles"""
    try:
        targets = get_targets()
        results = []
        
        for target in targets:
            if target['is_active']:
                # Simulation de test
                import time
                import random
                
                start_time = time.time()
                time.sleep(0.05)  # Simulation rapide
                end_time = time.time()
                
                response_time = (end_time - start_time) * 1000
                status = "online" if random.random() > 0.15 else "offline"
                
                add_monitoring_result(target['id'], status, response_time)
                
                results.append({
                    'target_id': target['id'],
                    'name': target['name'],
                    'status': status,
                    'response_time': round(response_time, 2)
                })
        
        return jsonify({
            'message': f'{len(results)} cibles vérifiées',
            'results': results
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': 'Erreur lors de la vérification'
        }), 500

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

# Templates personnalisés pour éviter les erreurs
@app.route('/templates/dashboard.html')
def dashboard_template():
    """Template dashboard personnalisé"""
    return render_template('dashboard.html')

@app.route('/templates/targets.html')
def targets_template():
    """Template targets personnalisé"""
    return render_template('targets.html')

@app.route('/templates/add_target.html')
def add_target_template():
    """Template add_target personnalisé"""
    return render_template('add_target.html')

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
            ('Stack Overflow', 'stackoverflow.com', 'url'),
            ('Localhost', '127.0.0.1', 'ip')
        ]
        
        for name, address, target_type in demo_targets:
            conn.execute(
                'INSERT INTO targets (name, address, target_type) VALUES (?, ?, ?)',
                (name, address, target_type)
            )
        
        conn.commit()
    
    conn.close()
    
    print("🚀 Démarrage de Net-Check Dashboard (version finale)...")
    print("📍 URL: http://localhost:5000")
    print("📊 API: http://localhost:5000/api-stats")
    print("🎯 Gestion: http://localhost:5000/targets")
    print("➕ Ajout: http://localhost:5000/targets/add")
    print("🌐 Templates: Utilisation des vrais templates Jinja2")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
