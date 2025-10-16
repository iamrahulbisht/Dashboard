"""
LRU Cache Implementation
Filesystem-based LRU cache with configurable size limits
"""

import os
import time
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import json

from config import Config
from database import DatabaseManager

logger = logging.getLogger(__name__)

class LRUCache:
    """LRU cache implementation with filesystem storage"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.cache_dir = Config.CACHE_DIR
        self.max_size_bytes = Config.CACHE_SIZE_GB * 1024 * 1024 * 1024  # Convert GB to bytes
        self.current_size_bytes = 0
        
        # Create cache directory if it doesn't exist
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # Load existing cache state
        self._load_cache_state()
    
    def _load_cache_state(self):
        """Load current cache state from database"""
        try:
            self.current_size_bytes = self.db_manager.get_total_cache_size()
            logger.info(f"Loaded cache state: {self.current_size_bytes / (1024*1024):.2f} MB")
        except Exception as e:
            logger.error(f"Error loading cache state: {e}")
            self.current_size_bytes = 0
    
    def _calculate_file_size(self, file_path: str) -> int:
        """Calculate file size in bytes"""
        try:
            if os.path.exists(file_path):
                return os.path.getsize(file_path)
            return 0
        except Exception as e:
            logger.error(f"Error calculating file size: {e}")
            return 0
    
    def _evict_oldest(self, required_space: int) -> int:
        """Evict oldest packages to make space"""
        try:
            evicted_size = 0
            evicted_count = 0
            
            # Get packages ordered by last access time (oldest first)
            old_packages = self.db_manager.get_oldest_packages()
            
            for package in old_packages:
                if evicted_size >= required_space:
                    break
                
                package_name = package['package_name']
                version = package['version']
                registry = package['registry']
                
                # Remove from filesystem
                cache_key = self._get_cache_key(package_name, version, registry)
                file_path = os.path.join(self.cache_dir, f"{cache_key}.tgz")
                
                if os.path.exists(file_path):
                    file_size = self._calculate_file_size(file_path)
                    os.remove(file_path)
                    evicted_size += file_size
                    evicted_count += 1
                    
                    # Remove from database
                    self.db_manager.delete_cached_package(package_name, version, registry)
                    
                    logger.info(f"Evicted {package_name}@{version} ({file_size} bytes)")
            
            self.current_size_bytes -= evicted_size
            logger.info(f"Evicted {evicted_count} packages, freed {evicted_size / (1024*1024):.2f} MB")
            
            return evicted_size
            
        except Exception as e:
            logger.error(f"Error evicting packages: {e}")
            return 0
    
    def _get_cache_key(self, package_name: str, version: str, registry: str) -> str:
        """Generate cache key for package"""
        import hashlib
        key_string = f"{registry}:{package_name}:{version}"
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def put(self, package_name: str, version: str, registry: str, file_path: str) -> bool:
        """Add package to cache"""
        try:
            if not os.path.exists(file_path):
                logger.error(f"File not found: {file_path}")
                return False
            
            file_size = self._calculate_file_size(file_path)
            if file_size == 0:
                logger.error(f"Empty file: {file_path}")
                return False
            
            # Check if we need to evict packages
            if self.current_size_bytes + file_size > self.max_size_bytes:
                required_space = (self.current_size_bytes + file_size) - self.max_size_bytes
                self._evict_oldest(required_space)
            
            # Move file to cache directory
            cache_key = self._get_cache_key(package_name, version, registry)
            cache_path = os.path.join(self.cache_dir, f"{cache_key}.tgz")
            
            if os.path.exists(cache_path):
                # File already exists, update access time
                self.db_manager.update_package_access(package_name, version, registry)
                return True
            
            # Move file to cache
            import shutil
            shutil.move(file_path, cache_path)
            
            # Update size
            self.current_size_bytes += file_size
            
            # Store metadata
            metadata = {
                'package_name': package_name,
                'version': version,
                'registry': registry,
                'file_size': file_size,
                'cached_at': datetime.now().isoformat(),
                'last_accessed': datetime.now().isoformat(),
                'download_count': 1
            }
            
            self.db_manager.add_cached_package(metadata)
            
            logger.info(f"Cached {package_name}@{version} ({file_size / (1024*1024):.2f} MB)")
            return True
            
        except Exception as e:
            logger.error(f"Error caching package: {e}")
            return False
    
    def get(self, package_name: str, version: str, registry: str) -> Optional[str]:
        """Get package from cache"""
        try:
            cache_key = self._get_cache_key(package_name, version, registry)
            cache_path = os.path.join(self.cache_dir, f"{cache_key}.tgz")
            
            if os.path.exists(cache_path):
                # Update access time
                self.db_manager.update_package_access(package_name, version, registry)
                return cache_path
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error getting package from cache: {e}")
            return None
    
    def delete(self, package_name: str, version: str, registry: str) -> bool:
        """Delete package from cache"""
        try:
            cache_key = self._get_cache_key(package_name, version, registry)
            cache_path = os.path.join(self.cache_dir, f"{cache_key}.tgz")
            
            if os.path.exists(cache_path):
                file_size = self._calculate_file_size(cache_path)
                os.remove(cache_path)
                self.current_size_bytes -= file_size
                
                # Remove from database
                self.db_manager.delete_cached_package(package_name, version, registry)
                
                logger.info(f"Deleted {package_name}@{version} from cache")
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"Error deleting package from cache: {e}")
            return False
    
    def clear(self) -> Dict[str, Any]:
        """Clear entire cache"""
        try:
            # Get stats before clearing
            total_packages = self.db_manager.get_total_packages()
            total_size = self.current_size_bytes
            
            # Remove all files
            import shutil
            if os.path.exists(self.cache_dir):
                shutil.rmtree(self.cache_dir)
                os.makedirs(self.cache_dir, exist_ok=True)
            
            # Clear database
            self.db_manager.clear_all_packages()
            
            # Reset size
            self.current_size_bytes = 0
            
            return {
                'success': True,
                'cleared_packages': total_packages,
                'cleared_size_bytes': total_size,
                'cleared_size_mb': round(total_size / (1024 * 1024), 2),
                'cleared_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return {
                'success': False,
                'error': str(e),
                'cleared_at': datetime.now().isoformat()
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            total_packages = self.db_manager.get_total_packages()
            total_size = self.current_size_bytes
            max_size = self.max_size_bytes
            
            return {
                'total_packages': total_packages,
                'current_size_bytes': total_size,
                'current_size_mb': round(total_size / (1024 * 1024), 2),
                'max_size_bytes': max_size,
                'max_size_mb': round(max_size / (1024 * 1024), 2),
                'usage_percentage': round((total_size / max_size) * 100, 2) if max_size > 0 else 0,
                'cache_dir': self.cache_dir,
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting cache stats: {e}")
            return {
                'total_packages': 0,
                'current_size_bytes': 0,
                'current_size_mb': 0,
                'max_size_bytes': self.max_size_bytes,
                'max_size_mb': round(self.max_size_bytes / (1024 * 1024), 2),
                'usage_percentage': 0,
                'cache_dir': self.cache_dir,
                'last_updated': datetime.now().isoformat()
            }
    
    def get_oldest_packages(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get oldest packages in cache"""
        try:
            return self.db_manager.get_oldest_packages(limit)
        except Exception as e:
            logger.error(f"Error getting oldest packages: {e}")
            return []
    
    def get_largest_packages(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get largest packages in cache"""
        try:
            return self.db_manager.get_largest_packages(limit)
        except Exception as e:
            logger.error(f"Error getting largest packages: {e}")
            return []
