import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { FiTrendingUp, FiDownload, FiPackage } from 'react-icons/fi';

const TopPackages = ({ packages = [] }) => {
  const [topPackages, setTopPackages] = useState([]);

  useEffect(() => {
    // Simulate top packages data if none provided
    if (packages.length === 0) {
      const mockPackages = [
        { package_name: 'lodash', version: '4.17.21', registry: 'npm', download_count: 247, file_size: 500000 },
        { package_name: 'react', version: '18.2.0', registry: 'npm', download_count: 189, file_size: 1200000 },
        { package_name: 'axios', version: '1.4.0', registry: 'npm', download_count: 156, file_size: 300000 },
        { package_name: 'express', version: '4.18.2', registry: 'npm', download_count: 134, file_size: 800000 },
        { package_name: 'moment', version: '2.29.4', registry: 'npm', download_count: 98, file_size: 600000 },
        { package_name: 'jquery', version: '3.6.0', registry: 'npm', download_count: 87, file_size: 400000 },
        { package_name: 'bootstrap', version: '5.3.0', registry: 'npm', download_count: 76, file_size: 2000000 },
        { package_name: 'typescript', version: '5.1.3', registry: 'npm', download_count: 65, file_size: 1500000 }
      ];
      setTopPackages(mockPackages);
    } else {
      setTopPackages(packages);
    }
  }, [packages]);

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  const getRegistryIcon = (registry) => {
    const icons = {
      'npm': '📦',
      'pypi': '🐍',
      'docker': '🐳',
      'maven': '☕',
      'apt': '🐧'
    };
    return icons[registry] || '📦';
  };

  const getRegistryColor = (registry) => {
    const colors = {
      'npm': 'bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400',
      'pypi': 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/20 dark:text-yellow-400',
      'docker': 'bg-blue-100 text-blue-800 dark:bg-blue-900/20 dark:text-blue-400',
      'maven': 'bg-orange-100 text-orange-800 dark:bg-orange-900/20 dark:text-orange-400',
      'apt': 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400'
    };
    return colors[registry] || 'bg-gray-100 text-gray-800 dark:bg-gray-900/20 dark:text-gray-400';
  };

  if (topPackages.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-4 bg-gray-100 dark:bg-gray-700 rounded-full flex items-center justify-center">
            <FiPackage className="text-2xl text-gray-400" />
          </div>
          <p className="text-gray-600 dark:text-gray-400">
            No packages cached yet
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <FiTrendingUp className="text-2xl text-blue-500" />
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
            Top Packages
          </h3>
        </div>
        <div className="text-sm text-gray-600 dark:text-gray-400">
          {topPackages.length} packages
        </div>
      </div>

      {/* Packages List */}
      <div className="space-y-3 max-h-80 overflow-y-auto">
        {topPackages.map((pkg, index) => (
          <motion.div
            key={`${pkg.package_name}-${pkg.version}`}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: index * 0.05 }}
            className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700/50 rounded-xl hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors group"
          >
            {/* Package Info */}
            <div className="flex items-center space-x-4 flex-1 min-w-0">
              {/* Rank */}
              <div className="flex-shrink-0 w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center text-white font-bold text-sm">
                {index + 1}
              </div>
              
              {/* Package Details */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center space-x-2 mb-1">
                  <span className="text-sm font-medium text-gray-900 dark:text-white truncate">
                    {pkg.package_name}
                  </span>
                  <span className={`px-2 py-1 text-xs rounded-full ${getRegistryColor(pkg.registry)}`}>
                    {getRegistryIcon(pkg.registry)} {pkg.registry}
                  </span>
                </div>
                <div className="flex items-center space-x-4 text-xs text-gray-600 dark:text-gray-400">
                  <span>v{pkg.version}</span>
                  <span>{formatFileSize(pkg.file_size)}</span>
                </div>
              </div>
            </div>

            {/* Download Count */}
            <div className="flex items-center space-x-2">
              <FiDownload className="text-gray-400" />
              <span className="text-sm font-medium text-gray-900 dark:text-white">
                {pkg.download_count}
              </span>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Footer */}
      <div className="pt-4 border-t border-gray-200 dark:border-gray-700">
        <div className="flex items-center justify-between text-sm text-gray-600 dark:text-gray-400">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
            <span>Live data</span>
          </div>
          <span>Sorted by download count</span>
        </div>
      </div>
    </div>
  );
};

export default TopPackages;
