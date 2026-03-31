from app import db
from datetime import datetime

class Target(db.Model):
    """Modèle pour les cibles de monitoring (IP/URL)"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=False)  # IP ou URL
    target_type = db.Column(db.String(10), nullable=False)  # 'ip' ou 'url'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relation avec les résultats de monitoring
    checks = db.relationship('MonitoringResult', backref='target', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Target {self.name} ({self.address})>'

class MonitoringResult(db.Model):
    """Modèle pour stocker les résultats des tests de monitoring"""
    id = db.Column(db.Integer, primary_key=True)
    target_id = db.Column(db.Integer, db.ForeignKey('target.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # 'online', 'offline', 'error'
    response_time = db.Column(db.Float)  # en millisecondes
    error_message = db.Column(db.Text)
    checked_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<MonitoringResult {self.target.name} - {self.status}>'
