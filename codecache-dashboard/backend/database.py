"""
Database Manager
SQLite database operations for CodeCache
"""

import sqlite3
import logging
import json
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import threading

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database manager for CodeCache SQLite database"""
    
    def __init__(self, db_path: str = 'codecache.db'):
        self.db_path = db_path
        self.lock = threading.RLock()
        self._initialize_connection()
    
    def _initialize_connection(self):
        """Initialize database connection and create tables"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            
            # Create tables
            self._create_tables(conn)
            conn.close()
    
    def _create_tables(self, conn: sqlite3.Connection):
        """Create database tables"""
        cursor = conn.cursor()
        
        # Cached packages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cached_packages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cache_key TEXT UNIQUE NOT NULL,
                package_name TEXT NOT NULL,
                version TEXT NOT NULL,
                registry TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                download_count INTEGER DEFAULT 1,
                first_cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_accessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ttl INTEGER DEFAULT 604800,
                vulnerability_status TEXT DEFAULT 'unknown',
                cve_ids TEXT,
                metadata TEXT
            )
        ''')
        
        # Request logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS request_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                client_ip TEXT NOT NULL,
                request_url TEXT NOT NULL,
                registry TEXT NOT NULL,
                cache_hit BOOLEAN NOT NULL,
                response_time_ms REAL,
                bytes_served INTEGER,
                status_code INTEGER
            )
        ''')
        
        # Pre-cache tasks table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS precache_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL,
                total_packages INTEGER NOT NULL,
                downloaded_packages INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                error_message TEXT,
                metadata TEXT
            )
        ''')
        
        # Vulnerability scans table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vulnerability_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                package_name TEXT NOT NULL,
                version TEXT NOT NULL,
                registry TEXT NOT NULL,
                scan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                vulnerabilities TEXT NOT NULL,
                summary TEXT NOT NULL,
                scanner TEXT NOT NULL
            )
        ''')
        
        # Cache statistics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cache_statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                hits INTEGER DEFAULT 0,
                misses INTEGER DEFAULT 0,
                total_size INTEGER DEFAULT 0,
                packages_count INTEGER DEFAULT 0,
                hit_rate REAL DEFAULT 0.0
            )
        ''')
        
        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_package_name ON cached_packages(package_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_last_accessed ON cached_packages(last_accessed_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON request_logs(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_vuln_package ON vulnerability_scans(package_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_stats_timestamp ON cache_statistics(timestamp)')
        
        # Create FTS5 virtual table for search
        cursor.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS packages_fts USING fts5(
                package_name, version, registry, metadata,
                content='cached_packages', content_rowid='id'
            )
        ''')
        
        conn.commit()
    
    def initialize_database(self):
        """Initialize database (public method)"""
        self._initialize_connection()
        logger.info("Database initialized successfully")
    
    def get_cache_statistics(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = conn.cursor()
            
            try:
                # Get total packages
                cursor.execute('SELECT COUNT(*) as count FROM cached_packages')
                total_packages = cursor.fetchone()['count']
                
                # Get total size
                cursor.execute('SELECT SUM(file_size) as total_size FROM cached_packages')
                total_size = cursor.fetchone()['total_size'] or 0
                
                # Get recent activity
                cursor.execute('''
                    SELECT COUNT(*) as count FROM request_logs 
                    WHERE timestamp > datetime('now', '-1 hour')
                ''')
                recent_requests = cursor.fetchone()['count']
                
                return {
                    'total_packages': total_packages,
                    'total_size': total_size,
                    'recent_requests': recent_requests
                }
            except Exception as e:
                logger.error(f"Error getting cache statistics: {e}")
                return {'total_packages': 0, 'total_size': 0, 'recent_requests': 0}
            finally:
                conn.close()
    
    def get_recent_files(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent cached files"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    SELECT package_name, version, registry, file_size, 
                           last_accessed_at, download_count
                    FROM cached_packages 
                    ORDER BY last_accessed_at DESC 
                    LIMIT ?
                ''', (limit,))
                
                return [dict(row) for row in cursor.fetchall()]
            except Exception as e:
                logger.error(f"Error getting recent files: {e}")
                return []
            finally:
                conn.close()
    
    def get_top_packages(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get top downloaded packages"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    SELECT package_name, version, registry, download_count, 
                           file_size, last_accessed_at
                    FROM cached_packages 
                    ORDER BY download_count DESC 
                    LIMIT ?
                ''', (limit,))
                
                return [dict(row) for row in cursor.fetchall()]
            except Exception as e:
                logger.error(f"Error getting top packages: {e}")
                return []
            finally:
                conn.close()
    
    def get_vulnerable_packages(self) -> List[Dict[str, Any]]:
        """Get packages with vulnerabilities"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    SELECT vs.package_name, vs.version, vs.registry, 
                           vs.vulnerabilities, vs.summary, vs.scan_date
                    FROM vulnerability_scans vs
                    WHERE vs.vulnerabilities != '[]'
                    ORDER BY vs.scan_date DESC
                ''')
                
                return [dict(row) for row in cursor.fetchall()]
            except Exception as e:
                logger.error(f"Error getting vulnerable packages: {e}")
                return []
            finally:
                conn.close()
    
    def search_packages(self, query: str, offline: bool = True) -> List[Dict[str, Any]]:
        """Search packages using FTS"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    SELECT cp.package_name, cp.version, cp.registry, 
                           cp.file_size, cp.download_count, cp.last_accessed_at
                    FROM cached_packages cp
                    JOIN packages_fts fts ON cp.id = fts.rowid
                    WHERE packages_fts MATCH ?
                    ORDER BY cp.download_count DESC
                    LIMIT 50
                ''', (f'"{query}"*',))
                
                return [dict(row) for row in cursor.fetchall()]
            except Exception as e:
                logger.error(f"Error searching packages: {e}")
                return []
            finally:
                conn.close()
    
    def store_package_metadata(self, cache_key: str, registry: str, package_name: str, 
                              version: str, file_size: int, file_path: str):
        """Store package metadata"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO cached_packages 
                    (cache_key, package_name, version, registry, file_path, file_size, 
                     first_cached_at, last_accessed_at)
                    VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                ''', (cache_key, package_name, version, registry, file_path, file_size))
                
                # Update FTS index
                cursor.execute('''
                    INSERT OR REPLACE INTO packages_fts 
                    (rowid, package_name, version, registry, metadata)
                    VALUES (last_insert_rowid(), ?, ?, ?, ?)
                ''', (package_name, version, registry, json.dumps({
                    'package_name': package_name,
                    'version': version,
                    'registry': registry,
                    'file_size': file_size
                })))
                
                conn.commit()
            except Exception as e:
                logger.error(f"Error storing package metadata: {e}")
            finally:
                conn.close()
    
    def store_vulnerability_scan(self, scan_result: Dict[str, Any]):
        """Store vulnerability scan result"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO vulnerability_scans 
                    (package_name, version, registry, vulnerabilities, summary, scanner)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    scan_result['package_name'],
                    scan_result['version'],
                    scan_result['registry'],
                    json.dumps(scan_result['vulnerabilities']),
                    json.dumps(scan_result['summary']),
                    scan_result['scanner']
                ))
                
                conn.commit()
            except Exception as e:
                logger.error(f"Error storing vulnerability scan: {e}")
            finally:
                conn.close()
    
    def get_vulnerability_summary(self) -> Dict[str, Any]:
        """Get vulnerability summary"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = conn.cursor()
            
            try:
                # Get total packages
                cursor.execute('SELECT COUNT(*) as count FROM cached_packages')
                total_packages = cursor.fetchone()['count']
                
                # Get vulnerable packages
                cursor.execute('''
                    SELECT COUNT(DISTINCT package_name) as count 
                    FROM vulnerability_scans 
                    WHERE vulnerabilities != '[]'
                ''')
                vulnerable_packages = cursor.fetchone()['count']
                
                # Get severity counts
                cursor.execute('''
                    SELECT summary FROM vulnerability_scans 
                    WHERE vulnerabilities != '[]'
                ''')
                
                severity_counts = {'critical': 0, 'high': 0, 'moderate': 0, 'low': 0}
                for row in cursor.fetchall():
                    summary = json.loads(row['summary'])
                    for severity in severity_counts:
                        severity_counts[severity] += summary.get(severity, 0)
                
                return {
                    'total_packages': total_packages,
                    'vulnerable_packages': vulnerable_packages,
                    **severity_counts
                }
            except Exception as e:
                logger.error(f"Error getting vulnerability summary: {e}")
                return {
                    'total_packages': 0,
                    'vulnerable_packages': 0,
                    'critical': 0,
                    'high': 0,
                    'moderate': 0,
                    'low': 0
                }
            finally:
                conn.close()
    
    def store_vulnerability_scan(self, scan_result: Dict[str, Any]):
        """Store vulnerability scan result"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO vulnerability_scans 
                    (package_name, version, registry, scan_date, vulnerabilities, severity_counts)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    scan_result['package_name'],
                    scan_result['version'],
                    scan_result['registry'],
                    scan_result['scan_date'],
                    json.dumps(scan_result['vulnerabilities']),
                    json.dumps(scan_result['severity_counts'])
                ))
                conn.commit()
                
            except Exception as e:
                logger.error(f"Error storing vulnerability scan: {e}")
            finally:
                conn.close()
    
    def get_vulnerability_scans(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent vulnerability scans"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    SELECT package_name, version, registry, scan_date, vulnerabilities, severity_counts
                    FROM vulnerability_scans
                    ORDER BY scan_date DESC
                    LIMIT ?
                ''', (limit,))
                
                results = []
                for row in cursor.fetchall():
                    results.append({
                        'package_name': row['package_name'],
                        'version': row['version'],
                        'registry': row['registry'],
                        'scan_date': row['scan_date'],
                        'vulnerabilities': json.loads(row['vulnerabilities']) if row['vulnerabilities'] else [],
                        'severity_counts': json.loads(row['severity_counts']) if row['severity_counts'] else {}
                    })
                
                return results
                
            except Exception as e:
                logger.error(f"Error getting vulnerability scans: {e}")
                return []
            finally:
                conn.close()
