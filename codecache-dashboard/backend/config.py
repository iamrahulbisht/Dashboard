"""
CodeCache Configuration
Centralized configuration management
"""

import os
from typing import List

class Config:
    """Application configuration"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'codecache-super-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', '1').lower() == '1'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000').split(',')
    
    # Cache Configuration
    CACHE_SIZE_GB = int(os.getenv('CACHE_SIZE_GB', 50))
    CACHE_DIR = os.getenv('CACHE_DIR', 'cache')
    TTL_DEFAULT = int(os.getenv('TTL_DEFAULT', 604800))  # 7 days in seconds
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///codecache.db')
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'codecache.db')
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS = int(os.getenv('RATE_LIMIT_REQUESTS', 100))
    RATE_LIMIT_WINDOW = int(os.getenv('RATE_LIMIT_WINDOW', 60))  # seconds
    
    # Registry URLs
    REGISTRY_URLS = {
        'npm': 'https://registry.npmjs.org',
        'pypi': 'https://pypi.org',
        'docker': 'https://registry-1.docker.io',
        'maven': 'https://repo1.maven.org/maven2',
        'apt': 'http://archive.ubuntu.com/ubuntu'
    }
    
    # Vulnerability Scanner
    VULNERABILITY_SCAN_INTERVAL = int(os.getenv('VULNERABILITY_SCAN_INTERVAL', 3600))  # 1 hour
    NPM_AUDIT_URL = 'https://registry.npmjs.org/-/npm/v1/security/audits/quick'
    
    # P2P Sync
    P2P_DISCOVERY_PORT = int(os.getenv('P2P_DISCOVERY_PORT', 5353))
    P2P_SYNC_PORT = int(os.getenv('P2P_SYNC_PORT', 8080))
    
    # Pre-cache Engine
    PRECACHE_MAX_CONCURRENT = int(os.getenv('PRECACHE_MAX_CONCURRENT', 10))
    PRECACHE_TIMEOUT = int(os.getenv('PRECACHE_TIMEOUT', 300))  # 5 minutes
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/codecache.log')
    
    # Security
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 100 * 1024 * 1024))  # 100MB
    ALLOWED_EXTENSIONS = {'.json', '.txt', '.xml', 'Dockerfile', '.lock', '.yml', '.yaml'}
    
    # Performance
    MAX_WORKERS = int(os.getenv('MAX_WORKERS', 10))
    CONNECTION_TIMEOUT = int(os.getenv('CONNECTION_TIMEOUT', 30))
    READ_TIMEOUT = int(os.getenv('READ_TIMEOUT', 60))
    
    @classmethod
    def get_registry_url(cls, registry: str) -> str:
        """Get registry URL for given registry type"""
        return cls.REGISTRY_URLS.get(registry, '')
    
    @classmethod
    def is_allowed_file(cls, filename: str) -> bool:
        """Check if file extension is allowed"""
        if not filename:
            return False
        return any(filename.endswith(ext) for ext in cls.ALLOWED_EXTENSIONS)
