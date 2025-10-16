"""
Proxy Server
Core caching logic for intercepting and caching package requests
"""

import os
import hashlib
import requests
import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import json

from config import Config
from database import DatabaseManager

logger = logging.getLogger(__name__)

class ProxyServer:
    """Main proxy server for caching package requests"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.session = requests.Session()
        
        # Create cache directory if it doesn't exist
        os.makedirs(Config.CACHE_DIR, exist_ok=True)
    
    def _get_cache_key(self, package_name: str, version: str, registry: str) -> str:
        """Generate cache key for package"""
        key_string = f"{registry}:{package_name}:{version}"
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _get_cache_path(self, cache_key: str) -> str:
        """Get filesystem path for cached package"""
        return os.path.join(Config.CACHE_DIR, f"{cache_key}.tgz")
    
    def _get_registry_url(self, registry: str) -> str:
        """Get registry URL for package type"""
        registry_urls = {
            'npm': 'https://registry.npmjs.org',
            'pypi': 'https://pypi.org/simple',
            'maven': 'https://repo1.maven.org/maven2',
            'docker': 'https://registry-1.docker.io',
            'apt': 'http://archive.ubuntu.com/ubuntu'
        }
        return registry_urls.get(registry, registry_urls['npm'])
    
    def _proxy_request(self, package_name: str, version: str, registry: str = 'npm') -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """Fetch package from origin registry and cache it"""
        try:
            # Get package info first
            package_info = self.get_package_info(package_name, version, registry)
            if not package_info:
                return False, None, None
            
            # Download package
            download_url = self._get_download_url(package_name, version, registry, package_info)
            if not download_url:
                return False, None, None
            
            # Download and cache
            cache_key = self._get_cache_key(package_name, version, registry)
            cache_path = self._get_cache_path(cache_key)
            
            response = self.session.get(download_url, stream=True, timeout=60)
            if response.status_code == 200:
                with open(cache_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                # Store metadata
                file_size = os.path.getsize(cache_path)
                metadata = {
                    'package_name': package_name,
                    'version': version,
                    'registry': registry,
                    'file_size': file_size,
                    'download_url': download_url,
                    'cached_at': datetime.now().isoformat(),
                    'last_accessed': datetime.now().isoformat(),
                    'download_count': 1
                }
                
                self.db_manager.add_cached_package(metadata)
                
                return True, cache_path, metadata
            else:
                logger.error(f"Failed to download package: {response.status_code}")
                return False, None, None
                
        except Exception as e:
            logger.error(f"Error proxying request: {e}")
            return False, None, None
    
    def _get_download_url(self, package_name: str, version: str, registry: str, package_info: Dict[str, Any]) -> Optional[str]:
        """Get download URL for package"""
        try:
            if registry == 'npm':
                if 'dist' in package_info and 'tarball' in package_info['dist']:
                    return package_info['dist']['tarball']
            elif registry == 'pypi':
                # PyPI packages are typically downloaded as wheels or source distributions
                # This is a simplified implementation
                return f"https://files.pythonhosted.org/packages/source/{package_name[0]}/{package_name}/{package_name}-{version}.tar.gz"
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting download URL: {e}")
            return None
    
    def handle_request(self, package_name: str, version: str, registry: str = 'npm') -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """Handle a package request"""
        try:
            # Check if package is cached
            cache_key = self._get_cache_key(package_name, version, registry)
            cache_path = self._get_cache_path(cache_key)
            
            if os.path.exists(cache_path):
                # Update access time
                self.db_manager.update_package_access(package_name, version, registry)
                return True, cache_path, self.db_manager.get_cached_package(package_name, version, registry)
            
            # Package not cached, fetch from origin
            return self._proxy_request(package_name, version, registry)
            
        except Exception as e:
            logger.error(f"Error handling request for {package_name}@{version}: {e}")
            return False, None, None
    
    def get_package_info(self, package_name: str, version: str, registry: str = 'npm') -> Optional[Dict[str, Any]]:
        """Get package information from registry"""
        try:
            registry_url = self._get_registry_url(registry)
            package_url = f"{registry_url}/{package_name}/{version}"
            
            response = self.session.get(package_url, timeout=30)
            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"Failed to fetch package info: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching package info: {e}")
            return None
    
    def get_package_versions(self, package_name: str, registry: str = 'npm') -> List[str]:
        """Get available versions for a package"""
        try:
            registry_url = self._get_registry_url(registry)
            package_url = f"{registry_url}/{package_name}"
            
            response = self.session.get(package_url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                if 'versions' in data:
                    return list(data['versions'].keys())
                elif 'dist-tags' in data:
                    return [data['dist-tags']['latest']]
            
            return []
            
        except Exception as e:
            logger.error(f"Error fetching package versions: {e}")
            return []
    
    def clear_cache(self) -> Dict[str, Any]:
        """Clear all cached packages"""
        try:
            cache_dir = Config.CACHE_DIR
            if os.path.exists(cache_dir):
                import shutil
                shutil.rmtree(cache_dir)
                os.makedirs(cache_dir, exist_ok=True)
            
            # Clear database
            self.db_manager.clear_all_packages()
            
            return {
                'success': True,
                'message': 'Cache cleared successfully',
                'cleared_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return {
                'success': False,
                'message': f'Error clearing cache: {e}',
                'cleared_at': datetime.now().isoformat()
            }
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            total_packages = self.db_manager.get_total_packages()
            total_size = self.db_manager.get_total_cache_size()
            top_packages = self.db_manager.get_top_packages(10)
            
            return {
                'total_packages': total_packages,
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'top_packages': top_packages,
                'cache_dir': Config.CACHE_DIR,
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting cache stats: {e}")
            return {
                'total_packages': 0,
                'total_size_bytes': 0,
                'total_size_mb': 0,
                'top_packages': [],
                'cache_dir': Config.CACHE_DIR,
                'last_updated': datetime.now().isoformat()
            }
