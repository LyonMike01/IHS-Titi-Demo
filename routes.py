from flask import Blueprint, render_template, request, jsonify, send_file, flash, session, redirect, url_for
from models import db, User, Site, Metric, Alert, Ticket, Token
from werkzeug.security import generate_password_hash, check_password_hash
import pandas as pd
from io import BytesIO
import requests  # For external API
import random

bp = Blueprint('routes', __name__)

def protected_route(func):
    def wrapper(*args, **kwargs):
        if not session.get('username'):
            return redirect(url_for('routes.login'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

# Login route (combined with signup)
@bp.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form.get('role')
        if not role or role == 'Select role':
            flash('Please select a role', 'danger')
            return render_template('login.html')
        user = User.query.filter_by(username=username).first()
        if user:
            if check_password_hash(user.password_hash, password):
                session['username'] = username
                session['role'] = role  # Update role if changed
                return redirect(url_for('routes.executive_summary'))
            else:
                flash('Invalid credentials', 'danger')
        else:
            # Create new user (signup)
            hashed_password = generate_password_hash(password)
            new_user = User(username=username, password_hash=hashed_password, role=role)
            db.session.add(new_user)
            db.session.commit()
            flash('Account created successfully! Logging in...', 'success')
            session['username'] = username
            session['role'] = role
            return redirect(url_for('routes.executive_summary'))
    return render_template('login.html')

# Logout route
@bp.route('/logout')
def logout():
    session.clear()  # Clear session (username, role, etc.)
    return redirect(url_for('routes.login'))

# Executive Summary
@bp.route('/executive_summary')
@protected_route
def executive_summary():
    # Fetch data from DB or mock
    data = {
        'sites_online': 1247,
        'sites_diesel': 68,
        'uptime_a': 96.2,
        'uptime_b': 87.5,
        'diesel_savings': '2.3',
        'meter_issues': 23,
        'vend_success': 98.7,
        'total_sites': 1315,
        'online_percent': 94.8,
        'online_change': 2.3,
        'diesel_percent': 5.2,
        'diesel_change': 1.8,
        'savings_litres': 15420,
        'savings_change': 18.2,
        'co2_reduction': 4.2,
        'meter_issues_activation': 12,
        'meter_issues_replacement': 11,
        'vend_transactions': 4521,
        'vend_change': 0.3,
        'vend_failures': 59,
        'vend_failures_percent': 1.3
    }
    return render_template('executive_summary.html', data=data)

# Grid Connection Status (with map)
@bp.route('/grid_connection_status')
@protected_route
def grid_connection_status():
    sites = Site.query.all()  # For map markers
    return render_template('grid_connection_status.html', sites=sites)

# Diesel Analytics
@bp.route('/diesel_analytics')
@protected_route
def diesel_analytics():
    # Fetch diesel-related metrics from DB (mock or real)
    # Example query: Aggregate diesel usage, costs, etc.
    # For demo, use mock values if DB is empty
    diesel_sites = Site.query.filter_by(status='Diesel').count() or 5  # Mock 5 if 0
    daily_usage = Metric.query.filter(Metric.diesel_usage_l > 0).with_entities(db.func.sum(Metric.diesel_usage_l)).scalar() or 1300  # Mock if 0
    diesel_price = 950  # Current price from web search (December 2025)
    estimated_cost = daily_usage * diesel_price
    efficiency = round(random.uniform(0.8, 0.95), 2)  # Mock efficiency L/kWh
    # Mock chart data for last 7 days
    consumption_data = [1000, 1200, 1500, 1800, 2000, 1600, 1300]  # Bar chart
    cost_data = [300000, 350000, 400000, 450000, 500000, 400000, 350000]  # Line chart
    disco_data = {'EKEDC': 40, 'IKEDC': 30, 'AEDC': 20, 'KEDCO': 10}  # Pie chart
    top_sites = [{'name': 'Site-001', 'usage': 500}, {'name': 'Site-002', 'usage': 400}, {'name': 'Site-003', 'usage': 300}]  # Table data with extra for demo
    data = {
        'diesel_sites': diesel_sites,
        'daily_usage': daily_usage,
        'estimated_cost': estimated_cost,
        'efficiency': efficiency,
        'consumption_data': consumption_data,
        'cost_data': cost_data,
        'disco_data': disco_data,
        'top_sites': top_sites
    }
    return render_template('diesel_analytics.html', data=data)

# API for real-time updates
@bp.route('/api/diesel_update', methods=['GET'])
def diesel_update():
    daily_usage = random.randint(1000, 2000)
    diesel_price = 950  # Current price
    estimated_cost = daily_usage * diesel_price
    efficiency = round(random.uniform(0.8, 0.95), 2)  # Mock efficiency
    data = {
        'consumption_data': [random.randint(1000, 2000) for _ in range(7)],
        'cost_data': [random.randint(300000, 500000) for _ in range(7)],
        'disco_data': {
            'EKEDC': random.randint(30, 50),
            'IKEDC': random.randint(20, 40),
            'AEDC': random.randint(10, 30),
            'KEDCO': random.randint(5, 15)
        },
        'daily_usage': daily_usage,
        'estimated_cost': estimated_cost,
        'efficiency': efficiency,
        'diesel_sites': random.randint(3, 10),
        'top_sites': [{'name': f'Site-00{i}', 'usage': random.randint(200, 600)} for i in range(1, 4)]
    }
    return jsonify(data)

# Alerts & Tickets
@bp.route('/alerts_tickets')
@protected_route
def alerts_tickets():
    # Fetch or mock alerts and tickets
    # Realistic mock data: Simulate various alert types with timestamps, sites
    alerts = [
        {'id': 1, 'type': 'Grid Outage', 'site': 'Site-10', 'timestamp': '12/16/2025, 4:38 PM', 'description': 'Power loss detected at feeder'},
        {'id': 2, 'type': 'Meter Tamper', 'site': 'Site-11', 'timestamp': '12/16/2025, 10:57 AM', 'description': 'Unauthorized access attempt'},
        {'id': 3, 'type': 'Diesel Low', 'site': 'Site-12', 'timestamp': '12/17/2025, 4:29 AM', 'description': 'Fuel level below 20%'},
        {'id': 4, 'type': 'Communication Loss', 'site': 'Site-13', 'timestamp': '12/17/2025, 5:47 AM', 'description': 'No signal from IoT device'},
        {'id': 5, 'type': 'Calibration Required', 'site': 'Site-14', 'timestamp': '12/17/2025, 2:13 PM', 'description': 'Meter accuracy check overdue'},
        {'id': 6, 'type': 'Grid Outage', 'site': 'Site-15', 'timestamp': '12/17/2025, 6:02 AM', 'description': 'Intermittent power fluctuations'}
    ]
    tickets = [
        {'id': 'T-2000', 'site': 'Site-30', 'priority': 'high', 'status': 'open', 'description': 'Urgent repair needed for transformer'},
        {'id': 'T-2001', 'site': 'Site-31', 'priority': 'medium', 'status': 'resolved', 'description': 'Software update applied'},
        {'id': 'T-2002', 'site': 'Site-32', 'priority': 'low', 'status': 'open', 'description': 'Routine maintenance scheduled'},
        {'id': 'T-2003', 'site': 'Site-33', 'priority': 'high', 'status': 'resolved', 'description': 'Vandalism reported and secured'},
        {'id': 'T-2004', 'site': 'Site-34', 'priority': 'medium', 'status': 'resolved', 'description': 'Battery replacement completed'},
        {'id': 'T-2005', 'site': 'Site-35', 'priority': 'low', 'status': 'resolved', 'description': 'Firmware upgrade'},
        {'id': 'T-2006', 'site': 'Site-36', 'priority': 'high', 'status': 'resolved', 'description': 'Overload protection activated'},
        {'id': 'T-2007', 'site': 'Site-37', 'priority': 'medium', 'status': 'resolved', 'description': 'Sensor recalibration'}
    ]
    # In production, query from DB: alerts = Alert.query.all(), etc.
    # Add filters: severities, priorities, statuses (mock dropdowns)
    severities = ['All Severities', 'Critical', 'High', 'Medium', 'Low']
    priorities = ['All Priorities', 'High', 'Medium', 'Low']
    statuses = ['All Status', 'Open', 'Resolved']
    data = {
        'alerts': alerts,
        'tickets': tickets,
        'severities': severities,
        'priorities': priorities,
        'statuses': statuses
    }
    return render_template('alerts_tickets.html', data=data)

# PWA Routes
@bp.route('/manifest.json')
def manifest():
    return send_from_directory('static', 'manifest.json')

@bp.route('/sw.js')
def service_worker():
    return """
    self.addEventListener('install', (e) => {
        e.waitUntil(
            caches.open('dashboard-cache').then((cache) => cache.addAll([
                '/',
                '/static/css/styles.css',
                '/static/js/script.js',
                // Add other assets
            ])),
        );
    });

    self.addEventListener('fetch', (e) => {
        e.respondWith(
            caches.match(e.request).then((response) => response || fetch(e.request)),
        );
    });
    """, 200, {'Content-Type': 'application/javascript'}

# DisCo SLA Tracking (with real-time updates)
@bp.route('/disco_sla_tracking')
@protected_route
def disco_sla_tracking():
    # Mock initial data
    data = {
        'avg_sla': 94.7,
        'open_outages': 45,
        'avg_response': 3.2,
        'sla_trend': [92, 93, 94, 94.5, 95, 94.8, 94.7],  # Last 7 days
        'outage_labels': ['EKEDC', 'IKEDC', 'AEDC', 'KEDCO'],
        'outage_data': [15, 12, 10, 8],
        'discos': [
            {'name': 'EKEDC', 'sla': 95.2, 'outages': 15},
            {'name': 'IKEDC', 'sla': 94.5, 'outages': 12},
            {'name': 'AEDC', 'sla': 93.8, 'outages': 10},
            {'name': 'KEDCO', 'sla': 95.3, 'outages': 8}
        ]
    }
    return render_template('disco_sla_tracking.html', data=data)

# API for SLA real-time updates
@bp.route('/api/sla_update', methods=['GET'])
def sla_update():
    data = {
        'avg_sla': round(random.uniform(90, 98), 1),
        'open_outages': random.randint(30, 60),
        'avg_response': round(random.uniform(2, 5), 1),
        'sla_trend': [round(random.uniform(90, 98), 1) for _ in range(7)],
        'outage_labels': ['EKEDC', 'IKEDC', 'AEDC', 'KEDCO'],
        'outage_data': [random.randint(5, 20) for _ in range(4)],
        'discos': [
            {'name': 'EKEDC', 'sla': round(random.uniform(90, 98), 1), 'outages': random.randint(5, 20)},
            {'name': 'IKEDC', 'sla': round(random.uniform(90, 98), 1), 'outages': random.randint(5, 20)},
            {'name': 'AEDC', 'sla': round(random.uniform(90, 98), 1), 'outages': random.randint(5, 20)},
            {'name': 'KEDCO', 'sla': round(random.uniform(90, 98), 1), 'outages': random.randint(5, 20)}
        ]
    }
    return jsonify(data)

# Meter Token Management
@bp.route('/meter_token_management', methods=['GET', 'POST'])
@protected_route
def meter_token_management():
    if request.method == 'POST':
        try:
            token = Token(meter_number=request.form['meter'], amount_ngn=float(request.form['amount']))
            db.session.add(token)
            db.session.commit()
            flash('Token generated successfully', 'success')
        except ValueError:
            flash('Invalid amount', 'danger')
    tokens = Token.query.all()
    return render_template('meter_token_management.html', tokens=tokens)

# Reports & Analytics (with real-time updates)
@bp.route('/reports_analytics')
@protected_route
def reports_analytics():
    # Mock initial data
    data = {
        'total_energy': 1250000,
        'avg_consumption': 41666,
        'peak_demand': 1500,
        'top_sites': [
            {'site': 'Site-001', 'region': 'Lagos', 'kwh': 150000},
            {'site': 'Site-002', 'region': 'Abuja', 'kwh': 120000},
            {'site': 'Site-003', 'region': 'Kano', 'kwh': 100000}
        ],
        'energy_data': [30000, 35000, 40000, 45000, 50000, 55000, 60000],  # Last 7 days
        'sector_data': [40, 30, 20, 10],
        'anomalies': ['Anomaly 1: High usage at Site-001', 'Anomaly 2: Low efficiency at Site-003']
    }
    return render_template('reports_analytics.html', data=data)

# API for reports real-time updates
@bp.route('/api/reports_update', methods=['GET'])
def reports_update():
    data = {
        'total_energy': random.randint(1000000, 1500000),
        'avg_consumption': random.randint(30000, 50000),
        'peak_demand': random.randint(1000, 2000),
        'top_sites': [
            {'site': f'Site-00{i}', 'region': random.choice(['Lagos', 'Abuja', 'Kano']), 'kwh': random.randint(80000, 200000)} for i in range(1, 4)
        ],
        'energy_data': [random.randint(20000, 70000) for _ in range(7)],
        'sector_data': [random.randint(10, 50) for _ in range(4)],
        'anomalies': [f'Anomaly {i}: Random issue at Site-00{i}' for i in range(1, 3)]
    }
    return jsonify(data)

# Export CSV example
@bp.route('/export_csv')
@protected_route
def export_csv():
    data = pd.DataFrame([{'col1': 'val1'}])  # From DB
    output = BytesIO()
    data.to_csv(output, index=False)
    output.seek(0)
    return send_file(output, mimetype='text/csv', download_name='report.csv')

# Mock external API integration
def fetch_grid_data():
    # Placeholder: replace with real API
    response = requests.get('https://mockapi.io/grid-data')
    if response.status_code == 200:
        data = response.json()
        # Save to DB
        metric = Metric(site_id=1, load_kw=data['load'], frequency_hz=data['freq'])
        db.session.add(metric)
        db.session.commit()