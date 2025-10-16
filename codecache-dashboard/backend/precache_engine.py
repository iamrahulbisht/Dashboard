"""
Pre-cache Engine
Smart dependency parsing and background pre-downloading
"""

import os
import json
import logging
import threading
import time
import uuid
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor

from config import Config
from database import DatabaseManager

logger = logging.getLogger(__name__)

class PreCacheEngine:
    """Smart pre-caching engine for dependency files"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.active_tasks = {}
        self.executor = ThreadPoolExecutor(max_workers=Config.PRECACHE_MAX_CONCURRENT)
        
        # Supported file types and their parsers
        self.parsers = {
            'package.json': self._parse_package_json,
            'package-lock.json': self._parse_package_lock,
            'requirements.txt': self._parse_requirements_txt,
            'pom.xml': self._parse_pom_xml,
            'Dockerfile': self._parse_dockerfile,
            'yarn.lock': self._parse_yarn_lock,
            'composer.json': self._parse_composer_json
        }
    
    def start_precache_task(self, file) -> str:
        """Start pre-caching task for uploaded file"""
        task_id = str(uuid.uuid4())
        
        # Store task in database
        self._store_precache_task(task_id, 'started', 0, 0)
        
        # Start background task
        self.executor.submit(self._process_precache_task, task_id, file)
        
        return task_id
    
    def _process_precache_task(self, task_id: str, file):
        """Process pre-caching task"""
        try:
            # Parse dependencies from file
            dependencies = self._parse_dependencies_file(file)
            
            if not dependencies:
                self._update_task_status(task_id, 'failed', 0, 0, 'No dependencies found')
                return
            
            # Update task with total count
            self._update_task_status(task_id, 'processing', len(dependencies), 0)
            
            # Pre-download packages
            downloaded_count = self._precache_packages(task_id, dependencies)
            
            # Mark task as completed
            self._update_task_status(task_id, 'completed', len(dependencies), downloaded_count)
            
        except Exception as e:
            logger.error(f"Error in pre-cache task {task_id}: {e}")
            self._update_task_status(task_id, 'failed', 0, 0, str(e))
    
    def _parse_dependencies_file(self, file) -> List[Dict[str, str]]:
        """Parse dependencies from uploaded file"""
        try:
            filename = file.filename.lower()
            
            # Determine file type and parse accordingly
            if 'package.json' in filename:
                return self._parse_package_json(file)
            elif 'package-lock.json' in filename:
                return self._parse_package_lock(file)
            elif 'requirements.txt' in filename:
                return self._parse_requirements_txt(file)
            elif 'pom.xml' in filename:
                return self._parse_pom_xml(file)
            elif 'dockerfile' in filename:
                return self._parse_dockerfile(file)
            elif 'yarn.lock' in filename:
                return self._parse_yarn_lock(file)
            elif 'composer.json' in filename:
                return self._parse_composer_json(file)
            else:
                logger.warning(f"Unsupported file type: {filename}")
                return []
                
        except Exception as e:
            logger.error(f"Error parsing dependencies file: {e}")
            return []
    
    def _parse_package_json(self, file) -> List[Dict[str, str]]:
        """Parse package.json file"""
        try:
            content = file.read().decode('utf-8')
            data = json.loads(content)
            
            dependencies = []
            
            # Parse dependencies
            for dep_type in ['dependencies', 'devDependencies', 'peerDependencies']:
                if dep_type in data:
                    for name, version in data[dep_type].items():
                        dependencies.append({
                            'name': name,
                            'version': version,
                            'registry': 'npm',
                            'type': dep_type
                        })
            
            return dependencies
            
        except Exception as e:
            logger.error(f"Error parsing package.json: {e}")
            return []
    
    def _parse_package_lock(self, file) -> List[Dict[str, str]]:
        """Parse package-lock.json file"""
        try:
            content = file.read().decode('utf-8')
            data = json.loads(content)
            
            dependencies = []
            
            # Parse packages from lock file
            if 'packages' in data:
                for package_path, package_data in data['packages'].items():
                    if package_path and not package_path.startswith('node_modules/'):
                        continue
                    
                    if 'version' in package_data:
                        package_name = package_path.replace('node_modules/', '')
                        dependencies.append({
                            'name': package_name,
                            'version': package_data['version'],
                            'registry': 'npm',
                            'type': 'lock'
                        })
            
            return dependencies
            
        except Exception as e:
            logger.error(f"Error parsing package-lock.json: {e}")
            return []
    
    def _parse_requirements_txt(self, file) -> List[Dict[str, str]]:
        """Parse requirements.txt file"""
        try:
            content = file.read().decode('utf-8')
            lines = content.strip().split('\n')
            
            dependencies = []
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                # Parse package name and version
                parts = line.split('==')
                if len(parts) == 2:
                    name = parts[0].strip()
                    version = parts[1].strip()
                    dependencies.append({
                        'name': name,
                        'version': version,
                        'registry': 'pypi',
                        'type': 'requirements'
                    })
            
            return dependencies
            
        except Exception as e:
            logger.error(f"Error parsing requirements.txt: {e}")
            return []
    
    def _parse_pom_xml(self, file) -> List[Dict[str, str]]:
        """Parse pom.xml file (simplified)"""
        try:
            content = file.read().decode('utf-8')
            
            # This is a simplified parser - in production, use xml.etree.ElementTree
            dependencies = []
            
            # Look for dependency patterns
            import re
            dep_pattern = r'<dependency>.*?<groupId>(.*?)</groupId>.*?<artifactId>(.*?)</artifactId>.*?<version>(.*?)</version>.*?</dependency>'
            matches = re.findall(dep_pattern, content, re.DOTALL)
            
            for group_id, artifact_id, version in matches:
                dependencies.append({
                    'name': f"{group_id}:{artifact_id}",
                    'version': version.strip(),
                    'registry': 'maven',
                    'type': 'pom'
                })
            
            return dependencies
            
        except Exception as e:
            logger.error(f"Error parsing pom.xml: {e}")
            return []
    
    def _parse_dockerfile(self, file) -> List[Dict[str, str]]:
        """Parse Dockerfile for base images"""
        try:
            content = file.read().decode('utf-8')
            lines = content.strip().split('\n')
            
            dependencies = []
            
            for line in lines:
                line = line.strip()
                if line.upper().startswith('FROM'):
                    # Extract image name and tag
                    parts = line.split()
                    if len(parts) >= 2:
                        image = parts[1]
                        if ':' in image:
                            name, version = image.split(':', 1)
                        else:
                            name = image
                            version = 'latest'
                        
                        dependencies.append({
                            'name': name,
                            'version': version,
                            'registry': 'docker',
                            'type': 'dockerfile'
                        })
            
            return dependencies
            
        except Exception as e:
            logger.error(f"Error parsing Dockerfile: {e}")
            return []
    
    def _parse_yarn_lock(self, file) -> List[Dict[str, str]]:
        """Parse yarn.lock file (simplified)"""
        try:
            content = file.read().decode('utf-8')
            lines = content.strip().split('\n')
            
            dependencies = []
            current_package = None
            
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    if not line.startswith(' '):
                        # Package name line
                        if '@' in line:
                            name, version = line.split('@', 1)
                            current_package = {
                                'name': name,
                                'version': version,
                                'registry': 'npm',
                                'type': 'yarn'
                            }
                    elif line.startswith('version') and current_package:
                        # Version line
                        version = line.split('"', 1)[1].split('"')[0]
                        current_package['version'] = version
                        dependencies.append(current_package)
                        current_package = None
            
            return dependencies
            
        except Exception as e:
            logger.error(f"Error parsing yarn.lock: {e}")
            return []
    
    def _parse_composer_json(self, file) -> List[Dict[str, str]]:
        """Parse composer.json file"""
        try:
            content = file.read().decode('utf-8')
            data = json.loads(content)
            
            dependencies = []
            
            # Parse require and require-dev
            for dep_type in ['require', 'require-dev']:
                if dep_type in data:
                    for name, version in data[dep_type].items():
                        dependencies.append({
                            'name': name,
                            'version': version,
                            'registry': 'composer',
                            'type': dep_type
                        })
            
            return dependencies
            
        except Exception as e:
            logger.error(f"Error parsing composer.json: {e}")
            return []
    
    def _precache_packages(self, task_id: str, dependencies: List[Dict[str, str]]) -> int:
        """Pre-cache packages from dependencies list"""
        downloaded_count = 0
        
        for i, dep in enumerate(dependencies):
            try:
                # Check if already cached
                if self._is_package_cached(dep['name'], dep['version'], dep['registry']):
                    continue
                
                # Download package
                if self._download_package(dep['name'], dep['version'], dep['registry']):
                    downloaded_count += 1
                
                # Update progress
                self._update_task_status(task_id, 'processing', len(dependencies), i + 1)
                
                # Rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Error pre-caching package {dep['name']}: {e}")
        
        return downloaded_count
    
    def _is_package_cached(self, name: str, version: str, registry: str) -> bool:
        """Check if package is already cached"""
        try:
            # Check database for existing package
            # This would be implemented with proper database query
            return False
        except Exception:
            return False
    
    def _download_package(self, name: str, version: str, registry: str) -> bool:
        """Download package to cache"""
        try:
            # Simulate package download
            logger.info(f"Pre-caching {registry} package: {name}@{version}")
            return True
            
        except Exception as e:
            logger.error(f"Error downloading package {name}@{version}: {e}")
            return False
    
    def _update_task_status(self, task_id: str, status: str, total: int, completed: int, error: str = None):
        """Update pre-cache task status"""
        try:
            self._store_precache_task(task_id, status, total, completed, error)
            
            # Store in active tasks for quick access
            self.active_tasks[task_id] = {
                'status': status,
                'total': total,
                'completed': completed,
                'error': error,
                'updated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error updating task status: {e}")
    
    def _store_precache_task(self, task_id: str, status: str, total: int, completed: int, error: str = None):
        """Store pre-cache task in database"""
        # This would store in database
        pass
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get pre-cache task status"""
        try:
            # Check active tasks first
            if task_id in self.active_tasks:
                return self.active_tasks[task_id]
            
            # Fallback to default
            return {
                'status': 'unknown',
                'total': 0,
                'completed': 0,
                'error': None
            }
            
        except Exception as e:
            logger.error(f"Error getting task status: {e}")
            return {
                'status': 'unknown',
                'total': 0,
                'completed': 0,
                'error': str(e)
            }
    
    def get_active_tasks(self) -> List[Dict[str, Any]]:
        """Get all active pre-cache tasks"""
        return list(self.active_tasks.values())
