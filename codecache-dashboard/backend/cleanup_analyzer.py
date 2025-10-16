"""
Cleanup Analyzer
Analyzes cache for duplicate packages and provides cleanup recommendations
"""

import os
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import json

from config import Config
from database import DatabaseManager
from lru_cache import LRUCache

logger = logging.getLogger(__name__)

class CleanupAnalyzer:
    """Analyzes cache for cleanup opportunities"""
    
    def __init__(self, db_manager: DatabaseManager, lru_cache: LRUCache):
        self.db_manager = db_manager
        self.lru_cache = lru_cache
    
    def analyze_duplicates(self) -> Dict[str, Any]:
        """Analyze cache for duplicate packages"""
        try:
            # Get all cached packages
            all_packages = self.db_manager.get_all_cached_packages()
            
            # Group by package name
            package_groups = {}
            for package in all_packages:
                package_name = package['package_name']
                if package_name not in package_groups:
                    package_groups[package_name] = []
                package_groups[package_name].append(package)
            
            # Find duplicates
            duplicates = []
            total_wasted_space = 0
            
            for package_name, versions in package_groups.items():
                if len(versions) > 1:
                    # Sort by last accessed (newest first)
                    versions.sort(key=lambda x: x['last_accessed'], reverse=True)
                    
                    # Keep the most recent version, mark others as duplicates
                    keep_version = versions[0]
                    duplicate_versions = versions[1:]
                    
                    duplicate_info = {
                        'package_name': package_name,
                        'keep_version': keep_version,
                        'duplicate_versions': duplicate_versions,
                        'wasted_space': sum(v['file_size'] for v in duplicate_versions),
                        'duplicate_count': len(duplicate_versions)
                    }
                    
                    duplicates.append(duplicate_info)
                    total_wasted_space += duplicate_info['wasted_space']
            
            return {
                'duplicates_found': len(duplicates),
                'total_wasted_space_bytes': total_wasted_space,
                'total_wasted_space_mb': round(total_wasted_space / (1024 * 1024), 2),
                'duplicates': duplicates,
                'analyzed_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing duplicates: {e}")
            return {
                'duplicates_found': 0,
                'total_wasted_space_bytes': 0,
                'total_wasted_space_mb': 0,
                'duplicates': [],
                'analyzed_at': datetime.now().isoformat(),
                'error': str(e)
            }
    
    def analyze_unused_packages(self, days_threshold: int = 30) -> Dict[str, Any]:
        """Analyze packages that haven't been accessed recently"""
        try:
            from datetime import timedelta
            cutoff_date = datetime.now() - timedelta(days=days_threshold)
            
            # Get packages not accessed recently
            unused_packages = self.db_manager.get_unused_packages(cutoff_date.isoformat())
            
            total_size = sum(package['file_size'] for package in unused_packages)
            
            return {
                'unused_packages_count': len(unused_packages),
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'days_threshold': days_threshold,
                'unused_packages': unused_packages,
                'analyzed_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing unused packages: {e}")
            return {
                'unused_packages_count': 0,
                'total_size_bytes': 0,
                'total_size_mb': 0,
                'days_threshold': days_threshold,
                'unused_packages': [],
                'analyzed_at': datetime.now().isoformat(),
                'error': str(e)
            }
    
    def analyze_large_packages(self, size_threshold_mb: int = 100) -> Dict[str, Any]:
        """Analyze large packages that might be candidates for cleanup"""
        try:
            size_threshold_bytes = size_threshold_mb * 1024 * 1024
            
            # Get large packages
            large_packages = self.db_manager.get_large_packages(size_threshold_bytes)
            
            total_size = sum(package['file_size'] for package in large_packages)
            
            return {
                'large_packages_count': len(large_packages),
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'size_threshold_mb': size_threshold_mb,
                'large_packages': large_packages,
                'analyzed_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing large packages: {e}")
            return {
                'large_packages_count': 0,
                'total_size_bytes': 0,
                'total_size_mb': 0,
                'size_threshold_mb': size_threshold_mb,
                'large_packages': [],
                'analyzed_at': datetime.now().isoformat(),
                'error': str(e)
            }
    
    def get_cleanup_recommendations(self) -> Dict[str, Any]:
        """Get comprehensive cleanup recommendations"""
        try:
            # Run all analyses
            duplicates_analysis = self.analyze_duplicates()
            unused_analysis = self.analyze_unused_packages()
            large_analysis = self.analyze_large_packages()
            
            # Calculate potential savings
            potential_savings = (
                duplicates_analysis['total_wasted_space_bytes'] +
                unused_analysis['total_size_bytes'] +
                large_analysis['total_size_bytes']
            )
            
            # Generate recommendations
            recommendations = []
            
            if duplicates_analysis['duplicates_found'] > 0:
                recommendations.append({
                    'type': 'duplicates',
                    'priority': 'high',
                    'description': f"Remove {duplicates_analysis['duplicates_found']} duplicate package versions",
                    'potential_savings_mb': duplicates_analysis['total_wasted_space_mb'],
                    'action': 'remove_duplicates'
                })
            
            if unused_analysis['unused_packages_count'] > 0:
                recommendations.append({
                    'type': 'unused',
                    'priority': 'medium',
                    'description': f"Remove {unused_analysis['unused_packages_count']} unused packages (30+ days)",
                    'potential_savings_mb': unused_analysis['total_size_mb'],
                    'action': 'remove_unused'
                })
            
            if large_analysis['large_packages_count'] > 0:
                recommendations.append({
                    'type': 'large',
                    'priority': 'low',
                    'description': f"Review {large_analysis['large_packages_count']} large packages (100+ MB)",
                    'potential_savings_mb': large_analysis['total_size_mb'],
                    'action': 'review_large'
                })
            
            return {
                'total_potential_savings_mb': round(potential_savings / (1024 * 1024), 2),
                'recommendations_count': len(recommendations),
                'recommendations': recommendations,
                'analyses': {
                    'duplicates': duplicates_analysis,
                    'unused': unused_analysis,
                    'large': large_analysis
                },
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating cleanup recommendations: {e}")
            return {
                'total_potential_savings_mb': 0,
                'recommendations_count': 0,
                'recommendations': [],
                'analyses': {},
                'generated_at': datetime.now().isoformat(),
                'error': str(e)
            }
    
    def execute_cleanup(self, cleanup_type: str, safe_mode: bool = True) -> Dict[str, Any]:
        """Execute cleanup based on type"""
        try:
            if cleanup_type == 'duplicates':
                return self._cleanup_duplicates(safe_mode)
            elif cleanup_type == 'unused':
                return self._cleanup_unused(safe_mode)
            elif cleanup_type == 'large':
                return self._cleanup_large(safe_mode)
            else:
                return {
                    'success': False,
                    'message': f'Unknown cleanup type: {cleanup_type}',
                    'cleaned_at': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Error executing cleanup: {e}")
            return {
                'success': False,
                'message': f'Error executing cleanup: {e}',
                'cleaned_at': datetime.now().isoformat()
            }
    
    def _cleanup_duplicates(self, safe_mode: bool = True) -> Dict[str, Any]:
        """Clean up duplicate packages"""
        try:
            duplicates_analysis = self.analyze_duplicates()
            cleaned_count = 0
            freed_space = 0
            
            for duplicate in duplicates_analysis['duplicates']:
                for version_info in duplicate['duplicate_versions']:
                    if safe_mode:
                        # In safe mode, just log what would be deleted
                        logger.info(f"Would delete {version_info['package_name']}@{version_info['version']}")
                    else:
                        # Actually delete the package
                        success = self.lru_cache.delete(
                            version_info['package_name'],
                            version_info['version'],
                            version_info['registry']
                        )
                        if success:
                            cleaned_count += 1
                            freed_space += version_info['file_size']
            
            return {
                'success': True,
                'cleanup_type': 'duplicates',
                'safe_mode': safe_mode,
                'cleaned_count': cleaned_count,
                'freed_space_bytes': freed_space,
                'freed_space_mb': round(freed_space / (1024 * 1024), 2),
                'cleaned_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error cleaning up duplicates: {e}")
            return {
                'success': False,
                'message': f'Error cleaning up duplicates: {e}',
                'cleaned_at': datetime.now().isoformat()
            }
    
    def _cleanup_unused(self, safe_mode: bool = True) -> Dict[str, Any]:
        """Clean up unused packages"""
        try:
            unused_analysis = self.analyze_unused_packages()
            cleaned_count = 0
            freed_space = 0
            
            for package in unused_analysis['unused_packages']:
                if safe_mode:
                    # In safe mode, just log what would be deleted
                    logger.info(f"Would delete unused {package['package_name']}@{package['version']}")
                else:
                    # Actually delete the package
                    success = self.lru_cache.delete(
                        package['package_name'],
                        package['version'],
                        package['registry']
                    )
                    if success:
                        cleaned_count += 1
                        freed_space += package['file_size']
            
            return {
                'success': True,
                'cleanup_type': 'unused',
                'safe_mode': safe_mode,
                'cleaned_count': cleaned_count,
                'freed_space_bytes': freed_space,
                'freed_space_mb': round(freed_space / (1024 * 1024), 2),
                'cleaned_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error cleaning up unused packages: {e}")
            return {
                'success': False,
                'message': f'Error cleaning up unused packages: {e}',
                'cleaned_at': datetime.now().isoformat()
            }
    
    def _cleanup_large(self, safe_mode: bool = True) -> Dict[str, Any]:
        """Clean up large packages (review only in safe mode)"""
        try:
            large_analysis = self.analyze_large_packages()
            
            if safe_mode:
                # In safe mode, just return the analysis
                return {
                    'success': True,
                    'cleanup_type': 'large',
                    'safe_mode': safe_mode,
                    'message': 'Large packages identified for review',
                    'large_packages_count': large_analysis['large_packages_count'],
                    'total_size_mb': large_analysis['total_size_mb'],
                    'cleaned_at': datetime.now().isoformat()
                }
            else:
                # In non-safe mode, delete large packages (use with caution)
                cleaned_count = 0
                freed_space = 0
                
                for package in large_analysis['large_packages']:
                    success = self.lru_cache.delete(
                        package['package_name'],
                        package['version'],
                        package['registry']
                    )
                    if success:
                        cleaned_count += 1
                        freed_space += package['file_size']
                
                return {
                    'success': True,
                    'cleanup_type': 'large',
                    'safe_mode': safe_mode,
                    'cleaned_count': cleaned_count,
                    'freed_space_bytes': freed_space,
                    'freed_space_mb': round(freed_space / (1024 * 1024), 2),
                    'cleaned_at': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Error cleaning up large packages: {e}")
            return {
                'success': False,
                'message': f'Error cleaning up large packages: {e}',
                'cleaned_at': datetime.now().isoformat()
            }
