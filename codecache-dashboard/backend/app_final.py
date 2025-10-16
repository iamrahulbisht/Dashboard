"""
CodeCache Dashboard - Final Working Version
Real-time monitoring dashboard with all required features
"""

import os
import sys
import logging
import threading
import time
import random
from datetime import datetime, timedelta
from flask import Flask, jsonify, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'codecache-dashboard-secret-key-2024'

# Configure CORS
CORS(app, origins=["http://localhost:3000", "http://127.0.0.1:3000"])

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins=["http://localhost:3000", "http://127.0.0.1:3000"])

# In-memory store of cache statistics
cache_stats = {
    'hits': 0,
    'misses': 0,
    'totalSize': 0,  # in MB
    'bandwidthSaved': 0,  # in MB
    'recentFiles': [],
    'chartData': []
}

# Generate initial chart data
def generate_initial_chart_data():
    """Generate initial chart data for the last 60 seconds"""
    now = datetime.now()
    data = []
    for i in range(60):
        timestamp = now - timedelta(seconds=60-i)
        data.append({
            'time': timestamp.strftime('%H:%M:%S'),
            'hits': random.randint(5, 25),
            'misses': random.randint(2, 10)
        })
    return data

# Initialize chart data
cache_stats['chartData'] = generate_initial_chart_data()

# Generate initial recent files
def generate_recent_files():
    """Generate initial recent files data"""
    files = []
    for i in range(10):
        timestamp = datetime.now() - timedelta(minutes=i*5)
        files.append({
            'url': f'https://registry.npmjs.org/package-{i+1}/-/package-{i+1}-1.0.{i}.tgz',
            'size': random.randint(50, 5000),  # KB
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S')
        })
    return files

cache_stats['recentFiles'] = generate_recent_files()

# Real-time data update function
def update_stats():
    """Update stats periodically for real-time updates"""
    while True:
        time.sleep(1)  # Update every second
        
        # Simulate cache activity
        new_hits = random.randint(1, 5)
        new_misses = random.randint(0, 2)
        
        cache_stats['hits'] += new_hits
        cache_stats['misses'] += new_misses
        cache_stats['totalSize'] = random.randint(100, 500)  # MB
        cache_stats['bandwidthSaved'] += new_hits * random.randint(1, 10)  # MB
        
        # Update chart data (keep last 60 data points)
        now = datetime.now()
        new_data_point = {
            'time': now.strftime('%H:%M:%S'),
            'hits': new_hits,
            'misses': new_misses
        }
        
        cache_stats['chartData'].append(new_data_point)
        if len(cache_stats['chartData']) > 60:
            cache_stats['chartData'].pop(0)
        
        # Update recent files (add new file occasionally)
        if random.random() < 0.3:  # 30% chance to add new file
            new_file = {
                'url': f'https://registry.npmjs.org/package-{random.randint(1, 100)}/-/package-{random.randint(1, 100)}-1.0.{random.randint(0, 9)}.tgz',
                'size': random.randint(50, 5000),
                'timestamp': now.strftime('%Y-%m-%d %H:%M:%S')
            }
            cache_stats['recentFiles'].insert(0, new_file)
            if len(cache_stats['recentFiles']) > 10:
                cache_stats['recentFiles'].pop()
        
        # Emit to all connected clients
        socketio.emit('stats_update', cache_stats)
        logger.info(f"Stats updated: hits={cache_stats['hits']}, misses={cache_stats['misses']}")

# Start background thread for real-time updates
stats_thread = threading.Thread(target=update_stats, daemon=True)
stats_thread.start()

# API Routes
@app.route('/api/stats')
def get_stats():
    """Get current cache statistics"""
    return jsonify(cache_stats)

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'uptime': 'running'
    })

# SocketIO Events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info(f"Client connected: {request.sid}")
    emit('connected', {'message': 'Connected to CodeCache Dashboard'})
    # Send current stats immediately
    emit('stats_update', cache_stats)

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info(f"Client disconnected: {request.sid}")

@socketio.on('request_stats')
def handle_stats_request():
    """Handle stats request from client"""
    emit('stats_update', cache_stats)

if __name__ == '__main__':
    logger.info("Starting CodeCache Dashboard Backend...")
    logger.info("Dashboard will be available at: http://localhost:5000")
    logger.info("API endpoints:")
    logger.info("  - GET /api/stats")
    logger.info("  - GET /api/health")
    logger.info("WebSocket events:")
    logger.info("  - stats_update (emitted every second)")
    logger.info("  - connect/disconnect")
    
    try:
        socketio.run(app, host='0.0.0.0', port=5000, debug=True)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Error starting server: {e}")
        sys.exit(1)
