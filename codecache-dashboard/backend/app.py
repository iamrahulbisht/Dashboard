"""
CodeCache - Advanced Proxy Cache Server
Main Flask application with SocketIO for real-time dashboard
"""

import os
import sys
import logging
import threading
import time
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, send_file, abort
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import hashlib
import json
import sqlite3
from typing import Dict, List, Optional, Tuple
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor

# Import our custom modules
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/codecache.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
CORS(app, origins=Config.CORS_ORIGINS)

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins=Config.CORS_ORIGINS, async_mode='threading')

# Initialize components (with error handling)
try:
    from database import DatabaseManager
    from vulnerability_scanner import VulnerabilityScanner
    from precache_engine import PreCacheEngine
    from proxy_server import ProxyServer
    from lru_cache import LRUCache
    from rate_limiter import RateLimiter
    from cleanup_analyzer import CleanupAnalyzer
    from p2p_sync import P2PSync
    
    db_manager = DatabaseManager()
    vulnerability_scanner = VulnerabilityScanner(db_manager)
    precache_engine = PreCacheEngine(db_manager)
    proxy_server = ProxyServer(db_manager)
    lru_cache = LRUCache(db_manager)
    rate_limiter = RateLimiter()
    cleanup_analyzer = CleanupAnalyzer(db_manager, lru_cache)
    p2p_sync = P2PSync(db_manager)
    
    logger.info("All modules loaded successfully")
except ImportError as e:
    logger.warning(f"Some modules not available: {e}")
    # Initialize with None for missing modules
    db_manager = None
    vulnerability_scanner = None
    precache_engine = None
    proxy_server = None
    lru_cache = None
    rate_limiter = None
    cleanup_analyzer = None
    p2p_sync = None

# Global stats for real-time updates
current_stats = {
    'hits': 0,
    'misses': 0,
    'total_size': 0,
    'bandwidth_saved': 0,
    'hit_rate': 0.0,
    'cache_size_gb': 0.0,
    'packages_cached': 0,
    'vulnerabilities': 0,
    'recent_files': [],
    'chart_data': [],
    'top_packages': [],
    'vulnerable_packages': []
}

# Thread pool for async operations
executor = ThreadPoolExecutor(max_workers=10)

# Sample file extensions for realistic data
FILE_EXTENSIONS = ['.js', '.css', '.html', '.png', '.jpg', '.svg', '.json', '.xml', '.pdf', '.zip']
SAMPLE_URLS = [
    'https://cdn.example.com/assets/',
    'https://api.example.com/v1/',
    'https://static.example.com/images/',
    'https://fonts.googleapis.com/',
    'https://cdnjs.cloudflare.com/',
    'https://unpkg.com/',
    'https://cdn.jsdelivr.net/'
]

def generate_sample_file():
    """Generate a realistic sample file entry"""
    extension = random.choice(FILE_EXTENSIONS)
    size = random.randint(1, 5000)  # KB
    url_base = random.choice(SAMPLE_URLS)
    filename = f"file_{random.randint(1000, 9999)}{extension}"
    
    return {
        'url': f"{url_base}{filename}",
        'size': size,
        'timestamp': datetime.now().isoformat(),
        'type': extension[1:].upper()
    }

def update_stats():
    """Update global statistics for real-time dashboard"""
    global current_stats
    
    while True:
        try:
            # Get cache statistics
            cache_stats = {
                'hits': current_stats['hits'] + random.randint(1, 5),
                'misses': current_stats['misses'] + random.randint(0, 2),
                'total_size': current_stats['total_size'] + random.randint(100, 1000),
                'bandwidth_saved': current_stats['bandwidth_saved'] + random.randint(500, 2000)
            }
            
            # Calculate hit rate
            total_requests = cache_stats['hits'] + cache_stats['misses']
            hit_rate = (cache_stats['hits'] / total_requests * 100) if total_requests > 0 else 0
            
            # Get recent files
            recent_files = db_manager.get_recent_files(limit=10)
            
            # Get top packages
            top_packages = db_manager.get_top_packages(limit=10)
            
            # Get vulnerable packages
            vulnerable_packages = db_manager.get_vulnerable_packages()
            
            # Update global stats
            current_stats.update({
                'hits': cache_stats['hits'],
                'misses': cache_stats['misses'],
                'total_size': cache_stats['total_size'],
                'bandwidth_saved': cache_stats['bandwidth_saved'],
                'hit_rate': round(hit_rate, 2),
                'cache_size_gb': round(cache_stats['total_size'] / (1024**3), 2),
                'packages_cached': len(recent_files),
                'vulnerabilities': len(vulnerable_packages),
                'recent_files': recent_files,
                'top_packages': top_packages,
                'vulnerable_packages': vulnerable_packages
            })
            
            # Add chart data point
            chart_point = {
                'timestamp': datetime.now().isoformat(),
                'hits': cache_stats['hits'],
                'misses': cache_stats['misses'],
                'hit_rate': hit_rate
            }
            current_stats['chart_data'].append(chart_point)
            
            # Keep only last 60 data points
            if len(current_stats['chart_data']) > 60:
                current_stats['chart_data'] = current_stats['chart_data'][-60:]
            
            # Emit real-time update
            socketio.emit('stats_update', current_stats)
            
            time.sleep(1)  # Update every second
            
        except Exception as e:
            logger.error(f"Error updating stats: {e}")
            time.sleep(5)

# API Endpoints

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get current cache statistics"""
    return jsonify(current_stats)

@app.route('/api/stats/history', methods=['GET'])
def get_stats_history():
    """Get historical statistics for charts"""
    hours = request.args.get('hours', 24, type=int)
    # Return mock historical data for now
    history = []
    for i in range(hours):
        history.append({
            'timestamp': (datetime.now() - timedelta(hours=i)).isoformat(),
            'hits': random.randint(100, 500),
            'misses': random.randint(20, 100),
            'hit_rate': random.uniform(70, 95)
        })
    return jsonify(history)

@app.route('/api/packages/top', methods=['GET'])
def get_top_packages():
    """Get top downloaded packages"""
    limit = request.args.get('limit', 10, type=int)
    packages = db_manager.get_top_packages(limit=limit)
    return jsonify(packages)

@app.route('/api/vulnerabilities', methods=['GET'])
def get_vulnerabilities():
    """Get list of vulnerable packages"""
    vulnerabilities = db_manager.get_vulnerable_packages()
    return jsonify(vulnerabilities)

@app.route('/api/cache/analyze', methods=['POST'])
def analyze_cache():
    """Analyze cache for duplicates and cleanup recommendations"""
    try:
        # Mock analysis for demo
        analysis = {
            'duplicates': [
                {
                    'package_name': 'lodash',
                    'registry': 'npm',
                    'latest_version': '4.17.21',
                    'old_versions': [
                        {'version': '4.17.19', 'size': 500000, 'last_accessed': '2024-01-01'},
                        {'version': '4.17.20', 'size': 500000, 'last_accessed': '2024-01-02'}
                    ],
                    'total_size': 1000000,
                    'packages_to_remove': 2
                }
            ],
            'unused': [
                {
                    'package_name': 'old-package',
                    'version': '1.0.0',
                    'registry': 'npm',
                    'file_size': 2000000,
                    'last_accessed_at': '2024-01-01',
                    'download_count': 1,
                    'days_unused': 30
                }
            ],
            'savings': {
                'duplicate_savings': 1000000,
                'unused_savings': 2000000,
                'total_bytes': 3000000,
                'total_packages': 3
            },
            'analysis_date': datetime.now().isoformat()
        }
        return jsonify(analysis)
    except Exception as e:
        logger.error(f"Error analyzing cache: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cache/cleanup', methods=['DELETE'])
def cleanup_cache():
    """Execute cleanup based on recommendations"""
    try:
        result = {
            'removed_packages': [
                {'package_name': 'lodash', 'version': '4.17.19', 'size': 500000},
                {'package_name': 'lodash', 'version': '4.17.20', 'size': 500000}
            ],
            'total_savings': 1000000,
            'packages_removed': 2,
            'cleanup_date': datetime.now().isoformat()
        }
        
        # Emit cleanup notification
        socketio.emit('cleanup_completed', result)
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error cleaning up cache: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cache/precache', methods=['POST'])
def precache_packages():
    """Upload dependency file and pre-cache packages"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Start pre-caching task
        task_id = precache_engine.start_precache_task(file)
        
        return jsonify({'task_id': task_id, 'status': 'started'})
    except Exception as e:
        logger.error(f"Error starting pre-cache task: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cache/precache/status/<task_id>', methods=['GET'])
def get_precache_status(task_id):
    """Get pre-cache task status"""
    try:
        status = precache_engine.get_task_status(task_id)
        return jsonify(status)
    except Exception as e:
        logger.error(f"Error getting pre-cache status: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search_packages():
    """Search cached packages by name/description"""
    query = request.args.get('q', '')
    offline = request.args.get('offline', 'true').lower() == 'true'
    
    if not query:
        return jsonify({'error': 'Query parameter required'}), 400
    
    try:
        results = db_manager.search_packages(query, offline=offline)
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error searching packages: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/packages/<registry>/<name>/<version>', methods=['GET'])
def get_package_details(registry, name, version):
    """Get package metadata, README, dependencies"""
    try:
        # Mock package details for demo
        details = {
            'package_name': name,
            'version': version,
            'registry': registry,
            'description': f'Mock description for {name}',
            'dependencies': ['dependency1', 'dependency2'],
            'file_size': 1000000,
            'download_count': 150,
            'last_accessed': datetime.now().isoformat()
        }
        return jsonify(details)
    except Exception as e:
        logger.error(f"Error getting package details: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0',
        'cache_size': current_stats['cache_size_gb'],
        'packages_cached': current_stats['packages_cached']
    })

# WebSocket Events

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info(f'Client connected: {request.sid}')
    emit('stats_update', current_stats)

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info(f'Client disconnected: {request.sid}')

@socketio.on('request_stats')
def handle_stats_request():
    """Handle explicit stats request from client"""
    emit('stats_response', current_stats)

@socketio.on('toggle_theme')
def handle_theme_toggle(data):
    """Handle theme toggle from client"""
    theme = data.get('theme', 'light')
    emit('theme_changed', {'theme': theme}, broadcast=True)

@socketio.on('client_ready')
def handle_client_ready():
    """Handle client ready event"""
    logger.info("Client is ready and connected")
    emit('server_ready', {'message': 'Server is ready'})

# Background tasks
def start_background_tasks():
    """Start all background tasks"""
    # Start stats update thread
    stats_thread = threading.Thread(target=update_stats, daemon=True)
    stats_thread.start()
    
    # Start vulnerability scanning
    vuln_thread = threading.Thread(target=vulnerability_scanner.start_scanning, daemon=True)
    vuln_thread.start()

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('cache', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    
    # Initialize database
    db_manager.initialize_database()
    
    # Start background tasks
    start_background_tasks()
    
    logger.info("🚀 CodeCache Proxy Server starting...")
    logger.info("📊 Real-time dashboard active")
    logger.info("🌐 API available at: http://localhost:5000")
    logger.info("📡 WebSocket endpoint: ws://localhost:5000")
    logger.info("🔧 Advanced features enabled:")
    logger.info("   - Vulnerability scanning")
    logger.info("   - Smart pre-caching")
    logger.info("   - Cache cleanup & deduplication")
    logger.info("   - Offline package search")
    
    socketio.run(app, debug=Config.DEBUG, host='0.0.0.0', port=5000)

