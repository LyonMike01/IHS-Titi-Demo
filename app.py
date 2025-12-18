from flask import Flask, current_app, render_template, request, jsonify, redirect, url_for, session
from flask_socketio import SocketIO, emit
from config import Config
from models import db, Metric  # Added Metric import to fix name error in fetch_diesel_data
from apscheduler.schedulers.background import BackgroundScheduler
import routes  # Import routes
import requests  # Added for API calls
import atexit  # For scheduler shutdown
import random  # For mock data simulation

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
socketio = SocketIO(app, async_mode='gevent')

# Create DB tables if not exist (for dev)
with app.app_context():
    db.create_all()

# Register blueprints or routes
app.register_blueprint(routes.bp)

# Context processor for current_user in templates
@app.context_processor
def inject_current_user():
    return dict(current_user=session.get('username'))

# Custom filter for number formatting (fixes 'number_format' error in templates)
@app.template_filter('number_format')
def number_format(value):
    try:
        return "{:,}".format(int(value))
    except ValueError:
        return value  # Return as is if not numeric

@socketio.on('connect')
def handle_connect():
    emit('status', {'msg': 'Connected'})

# Mock real-time update (every 60s, but triggered via JS poll for MVP)
@socketio.on('refresh_data')
def refresh_data():
    # Fetch latest metrics from DB or external API
    data = {'uptime': 96.2, 'savings': 'N2.3M'}  # Mock
    emit('update', data)


def fetch_diesel_data():
    with current_app.app_context():
        try:
            # Use a valid mock API (jsonplaceholder for demo)
            response = requests.get('https://jsonplaceholder.typicode.com/posts')
            if response.status_code == 200:
                data = response.json()
                # Simulate diesel data from JSON (e.g., use first few items)
                for item in data[:5]:  # Limit to 5 for demo
                    metric = Metric(
                        site_id=item['id'],
                        diesel_usage_l=random.uniform(100, 500),  # Mock usage
                        # Add other fields as needed
                    )
                    db.session.add(metric)
                db.session.commit()
                socketio.emit('update_diesel', {'msg': 'Diesel data updated'})
        except Exception as e:
            print(f"Error in fetch_diesel_data: {str(e)}")  # Log errors instead of crashing

scheduler = BackgroundScheduler()
scheduler.add_job(func=fetch_diesel_data, trigger="interval", seconds=60)
scheduler.start()

# Shutdown scheduler gracefully on exit
atexit.register(lambda: scheduler.shutdown())

if __name__ == '__main__':
    socketio.run(app, debug=True)