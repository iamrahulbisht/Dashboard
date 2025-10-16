import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import PropTypes from 'prop-types';

const RecentFiles = ({ files = [] }) => {
  const [sortBy, setSortBy] = useState('timestamp');
  const [sortOrder, setSortOrder] = useState('desc');

  // Sort files based on selected criteria
  const sortedFiles = [...files].sort((a, b) => {
    let aValue, bValue;
    
    switch (sortBy) {
      case 'size':
        aValue = a.size;
        bValue = b.size;
        break;
      case 'type':
        aValue = a.type || '';
        bValue = b.type || '';
        break;
      default:
        aValue = new Date(a.timestamp);
        bValue = new Date(b.timestamp);
    }

    if (sortOrder === 'asc') {
      return aValue > bValue ? 1 : -1;
    } else {
      return aValue < bValue ? 1 : -1;
    }
  });

  // Format file size
  const formatFileSize = (sizeInKB) => {
    if (sizeInKB < 1024) {
      return `${sizeInKB} KB`;
    } else {
      return `${(sizeInKB / 1024).toFixed(1)} MB`;
    }
  };

  // Format timestamp
  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffInSeconds = Math.floor((now - date) / 1000);

    if (diffInSeconds < 60) {
      return `${diffInSeconds}s ago`;
    } else if (diffInSeconds < 3600) {
      return `${Math.floor(diffInSeconds / 60)}m ago`;
    } else {
      return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
      });
    }
  };

  // Get file type icon
  const getFileIcon = (type) => {
    const iconMap = {
      'JS': '📄',
      'CSS': '🎨',
      'HTML': '🌐',
      'PNG': '🖼️',
      'JPG': '🖼️',
      'SVG': '🎨',
      'JSON': '📋',
      'XML': '📄',
      'PDF': '📕',
      'ZIP': '📦'
    };
    return iconMap[type] || '📄';
  };

  // Get file type color
  const getFileTypeColor = (type) => {
    const colorMap = {
      'JS': 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/20 dark:text-yellow-400',
      'CSS': 'bg-blue-100 text-blue-800 dark:bg-blue-900/20 dark:text-blue-400',
      'HTML': 'bg-orange-100 text-orange-800 dark:bg-orange-900/20 dark:text-orange-400',
      'PNG': 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400',
      'JPG': 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400',
      'SVG': 'bg-purple-100 text-purple-800 dark:bg-purple-900/20 dark:text-purple-400',
      'JSON': 'bg-gray-100 text-gray-800 dark:bg-gray-900/20 dark:text-gray-400',
      'XML': 'bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400',
      'PDF': 'bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400',
      'ZIP': 'bg-indigo-100 text-indigo-800 dark:bg-indigo-900/20 dark:text-indigo-400'
    };
    return colorMap[type] || 'bg-gray-100 text-gray-800 dark:bg-gray-900/20 dark:text-gray-400';
  };

  if (files.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-4 bg-gray-100 dark:bg-gray-700 rounded-full flex items-center justify-center">
            <span className="text-2xl">📁</span>
          </div>
          <p className="text-gray-600 dark:text-gray-400">
            No recent files cached yet
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Sort Controls */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <span className="text-sm text-gray-600 dark:text-gray-400">Sort by:</span>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="px-3 py-1 text-sm border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="timestamp">Time</option>
            <option value="size">Size</option>
            <option value="type">Type</option>
          </select>
          <button
            onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
            className="p-1 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors"
            title={`Sort ${sortOrder === 'asc' ? 'descending' : 'ascending'}`}
          >
            {sortOrder === 'asc' ? '↑' : '↓'}
          </button>
        </div>
        <div className="text-sm text-gray-600 dark:text-gray-400">
          {files.length} files
        </div>
      </div>

      {/* Files List */}
      <div className="space-y-2 max-h-96 overflow-y-auto">
        <AnimatePresence>
          {sortedFiles.map((file, index) => (
            <motion.div
              key={`${file.url}-${file.timestamp}`}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              transition={{ duration: 0.3, delay: index * 0.05 }}
              className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors group"
            >
              {/* File Info */}
              <div className="flex items-center space-x-4 flex-1 min-w-0">
                <div className="text-2xl">
                  {getFileIcon(file.type)}
                </div>
                
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2 mb-1">
                    <span className="text-sm font-medium text-gray-900 dark:text-white truncate">
                      {file.url.split('/').pop()}
                    </span>
                    <span className={`px-2 py-1 text-xs rounded-full ${getFileTypeColor(file.type)}`}>
                      {file.type}
                    </span>
                  </div>
                  <p className="text-xs text-gray-600 dark:text-gray-400 truncate">
                    {file.url}
                  </p>
                </div>
              </div>

              {/* File Stats */}
              <div className="flex items-center space-x-4 text-sm text-gray-600 dark:text-gray-400">
                <div className="text-right">
                  <div className="font-medium text-gray-900 dark:text-white">
                    {formatFileSize(file.size)}
                  </div>
                  <div className="text-xs">
                    {formatTimestamp(file.timestamp)}
                  </div>
                </div>
                
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" title="Cached"></div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Footer */}
      <div className="pt-4 border-t border-gray-200 dark:border-gray-700">
        <div className="flex items-center justify-between text-sm text-gray-600 dark:text-gray-400">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
            <span>Real-time updates</span>
          </div>
          <span>Showing last 10 cached files</span>
        </div>
      </div>
    </div>
  );
};

RecentFiles.propTypes = {
  files: PropTypes.arrayOf(PropTypes.shape({
    url: PropTypes.string.isRequired,
    size: PropTypes.number.isRequired,
    timestamp: PropTypes.string.isRequired,
    type: PropTypes.string
  }))
};

export default RecentFiles;

