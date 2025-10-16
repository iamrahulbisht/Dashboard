"""
Rate Limiter
Per-client rate limiting for API requests
"""

import time
import logging
from typing import Dict, Optional
from collections import defaultdict, deque
from functools import wraps

from config import Config

logger = logging.getLogger(__name__)

class RateLimiter:
    """Rate limiter for API requests"""
    
    def __init__(self):
        self.requests = defaultdict(deque)  # IP -> deque of timestamps
        self.window_seconds = Config.RATE_LIMIT_WINDOW_SECONDS
        self.max_requests = Config.RATE_LIMIT_MAX_REQUESTS
    
    def _cleanup_old_requests(self, ip: str):
        """Remove old requests outside the time window"""
        current_time = time.time()
        cutoff_time = current_time - self.window_seconds
        
        # Remove requests older than the window
        while self.requests[ip] and self.requests[ip][0] < cutoff_time:
            self.requests[ip].popleft()
    
    def is_rate_limited(self, ip: str) -> bool:
        """Check if IP is rate limited"""
        try:
            self._cleanup_old_requests(ip)
            
            # Check if we're at the limit
            if len(self.requests[ip]) >= self.max_requests:
                return True
            
            # Add current request
            self.requests[ip].append(time.time())
            return False
            
        except Exception as e:
            logger.error(f"Error checking rate limit: {e}")
            return False
    
    def get_remaining_requests(self, ip: str) -> int:
        """Get remaining requests for IP"""
        try:
            self._cleanup_old_requests(ip)
            return max(0, self.max_requests - len(self.requests[ip]))
        except Exception as e:
            logger.error(f"Error getting remaining requests: {e}")
            return 0
    
    def get_reset_time(self, ip: str) -> float:
        """Get time when rate limit resets for IP"""
        try:
            if not self.requests[ip]:
                return time.time()
            
            # Reset time is when the oldest request expires
            oldest_request = self.requests[ip][0]
            return oldest_request + self.window_seconds
            
        except Exception as e:
            logger.error(f"Error getting reset time: {e}")
            return time.time()
    
    def get_stats(self, ip: str) -> Dict[str, any]:
        """Get rate limit stats for IP"""
        try:
            self._cleanup_old_requests(ip)
            
            return {
                'ip': ip,
                'current_requests': len(self.requests[ip]),
                'max_requests': self.max_requests,
                'remaining_requests': self.get_remaining_requests(ip),
                'window_seconds': self.window_seconds,
                'reset_time': self.get_reset_time(ip),
                'is_limited': self.is_rate_limited(ip)
            }
            
        except Exception as e:
            logger.error(f"Error getting rate limit stats: {e}")
            return {
                'ip': ip,
                'current_requests': 0,
                'max_requests': self.max_requests,
                'remaining_requests': self.max_requests,
                'window_seconds': self.window_seconds,
                'reset_time': time.time(),
                'is_limited': False
            }
    
    def clear_ip(self, ip: str) -> bool:
        """Clear rate limit for specific IP"""
        try:
            if ip in self.requests:
                del self.requests[ip]
                return True
            return False
        except Exception as e:
            logger.error(f"Error clearing IP rate limit: {e}")
            return False
    
    def clear_all(self) -> bool:
        """Clear all rate limits"""
        try:
            self.requests.clear()
            return True
        except Exception as e:
            logger.error(f"Error clearing all rate limits: {e}")
            return False
    
    def get_all_stats(self) -> Dict[str, Dict[str, any]]:
        """Get rate limit stats for all IPs"""
        try:
            stats = {}
            for ip in list(self.requests.keys()):
                stats[ip] = self.get_stats(ip)
            return stats
        except Exception as e:
            logger.error(f"Error getting all rate limit stats: {e}")
            return {}

def rate_limit(rate_limiter: RateLimiter):
    """Decorator for rate limiting Flask routes"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import request, jsonify
            
            # Get client IP
            client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
            if client_ip:
                client_ip = client_ip.split(',')[0].strip()
            
            # Check rate limit
            if rate_limiter.is_rate_limited(client_ip):
                stats = rate_limiter.get_stats(client_ip)
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'message': f'Too many requests. Try again in {int(stats["reset_time"] - time.time())} seconds.',
                    'rate_limit': stats
                }), 429
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
