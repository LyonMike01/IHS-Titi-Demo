from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # e.g., 'Operations Manager', 'Super Admin'

class Site(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    region = db.Column(db.String(100))
    disco = db.Column(db.String(50))  # e.g., 'EKEDC'
    status = db.Column(db.String(50))  # e.g., 'Online', 'Offline'
    latitude = db.Column(db.Float)  # For map
    longitude = db.Column(db.Float)

class Metric(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey('site.id'))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    load_kw = db.Column(db.Float)
    frequency_hz = db.Column(db.Float)
    uptime_percent = db.Column(db.Float)
    diesel_usage_l = db.Column(db.Float)
    # Add more as needed (e.g., SLA, outages)

class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(100))  # e.g., 'Grid Outage'
    site_id = db.Column(db.Integer, db.ForeignKey('site.id'))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    priority = db.Column(db.String(50))  # e.g., 'high'
    status = db.Column(db.String(50))  # e.g., 'open'

class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    alert_id = db.Column(db.Integer, db.ForeignKey('alert.id'))
    site = db.Column(db.String(100))
    priority = db.Column(db.String(50))
    status = db.Column(db.String(50))

class Token(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    meter_number = db.Column(db.String(50))
    customer_id = db.Column(db.String(50))
    amount_ngn = db.Column(db.Float)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

