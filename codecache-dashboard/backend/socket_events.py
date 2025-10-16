"""
SocketIO Event Handlers for CodeCache Dashboard
Additional event handlers for real-time communication
"""

from flask_socketio import emit
import json

def register_socket_events(socketio):
    """Register additional socket events"""
    
    @socketio.on('request_stats')
    def handle_stats_request():
        """Handle explicit stats request from client"""
        from app import cache_stats
        emit('stats_response', cache_stats)
    
    @socketio.on('toggle_theme')
    def handle_theme_toggle(data):
        """Handle theme toggle from client"""
        theme = data.get('theme', 'light')
        emit('theme_changed', {'theme': theme}, broadcast=True)
    
    @socketio.on('client_ready')
    def handle_client_ready():
        """Handle client ready event"""
        print("Client is ready and connected")
        emit('server_ready', {'message': 'Server is ready'})

