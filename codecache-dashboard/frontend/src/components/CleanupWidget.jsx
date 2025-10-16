import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { FiTrash2, FiAlertTriangle, FiCheck, FiLoader, FiRefreshCw } from 'react-icons/fi';
import toast from 'react-hot-toast';

const CleanupWidget = () => {
  const [analysis, setAnalysis] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isCleaning, setIsCleaning] = useState(false);
  const [cleanupResult, setCleanupResult] = useState(null);

  const analyzeCache = async () => {
    setIsAnalyzing(true);
    try {
      const response = await fetch('/api/cache/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      const result = await response.json();
      if (response.ok) {
        setAnalysis(result);
        toast.success('Cache analysis completed');
      } else {
        throw new Error(result.error || 'Analysis failed');
      }
    } catch (error) {
      console.error('Analysis error:', error);
      toast.error(error.message || 'Analysis failed');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const executeCleanup = async () => {
    setIsCleaning(true);
    try {
      const response = await fetch('/api/cache/cleanup', {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      const result = await response.json();
      if (response.ok) {
        setCleanupResult(result);
        toast.success(`Cleanup completed! Saved ${formatBytes(result.total_savings)}`);
        // Refresh analysis
        setTimeout(analyzeCache, 1000);
      } else {
        throw new Error(result.error || 'Cleanup failed');
      }
    } catch (error) {
      console.error('Cleanup error:', error);
      toast.error(error.message || 'Cleanup failed');
    } finally {
      setIsCleaning(false);
    }
  };

  const formatBytes = (bytes) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  const getRiskColor = (risk) => {
    const colors = {
      'low': 'text-green-600 dark:text-green-400',
      'medium': 'text-yellow-600 dark:text-yellow-400',
      'high': 'text-red-600 dark:text-red-400'
    };
    return colors[risk] || colors['low'];
  };

  const getRiskIcon = (risk) => {
    const icons = {
      'low': '✅',
      'medium': '⚠️',
      'high': '🚨'
    };
    return icons[risk] || icons['low'];
  };

  // Auto-analyze on component mount
  useEffect(() => {
    analyzeCache();
  }, []);

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <FiTrash2 className="text-2xl text-orange-500" />
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
            Cache Cleanup
          </h3>
        </div>
        <button
          onClick={analyzeCache}
          disabled={isAnalyzing}
          className="flex items-center space-x-1 px-3 py-1 text-sm bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50 transition-colors"
        >
          <FiRefreshCw className={`w-4 h-4 ${isAnalyzing ? 'animate-spin' : ''}`} />
          <span>{isAnalyzing ? 'Analyzing...' : 'Analyze'}</span>
        </button>
      </div>

      {/* Analysis Results */}
      {isAnalyzing ? (
        <div className="h-32 flex items-center justify-center">
          <div className="text-center">
            <FiLoader className="w-8 h-8 mx-auto mb-2 text-blue-500 animate-spin" />
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Analyzing cache for cleanup opportunities...
            </p>
          </div>
        </div>
      ) : analysis ? (
        <div className="space-y-4">
          {/* Summary */}
          <div className="p-4 bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20 rounded-xl border border-blue-200 dark:border-blue-800">
            <div className="flex items-center justify-between mb-2">
              <h4 className="font-medium text-gray-900 dark:text-white">
                Cleanup Summary
              </h4>
              <span className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                {formatBytes(analysis.savings.total_bytes)}
              </span>
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              {analysis.savings.total_packages} packages can be removed to save space
            </p>
          </div>

          {/* Recommendations */}
          <div className="space-y-3">
            {analysis.duplicates.length > 0 && (
              <div className="p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <span className="text-lg">🔄</span>
                    <span className="font-medium text-gray-900 dark:text-white">
                      Duplicate Versions
                    </span>
                  </div>
                  <span className={`text-sm font-medium ${getRiskColor('low')}`}>
                    {getRiskIcon('low')} Low Risk
                  </span>
                </div>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
                  {analysis.duplicates.length} packages have multiple versions
                </p>
                <div className="text-xs text-gray-500 dark:text-gray-400">
                  Potential savings: {formatBytes(analysis.savings.duplicate_savings)}
                </div>
              </div>
            )}

            {analysis.unused.length > 0 && (
              <div className="p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <span className="text-lg">📦</span>
                    <span className="font-medium text-gray-900 dark:text-white">
                      Unused Packages
                    </span>
                  </div>
                  <span className={`text-sm font-medium ${getRiskColor('medium')}`}>
                    {getRiskIcon('medium')} Medium Risk
                  </span>
                </div>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
                  {analysis.unused.length} packages unused for 30+ days
                </p>
                <div className="text-xs text-gray-500 dark:text-gray-400">
                  Potential savings: {formatBytes(analysis.savings.unused_savings)}
                </div>
              </div>
            )}
          </div>

          {/* Cleanup Button */}
          {analysis.savings.total_bytes > 0 && (
            <motion.button
              onClick={executeCleanup}
              disabled={isCleaning}
              className="w-full flex items-center justify-center space-x-2 px-4 py-3 bg-gradient-to-r from-orange-500 to-red-500 text-white rounded-xl hover:from-orange-600 hover:to-red-600 disabled:opacity-50 transition-all duration-300"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              {isCleaning ? (
                <FiLoader className="w-5 h-5 animate-spin" />
              ) : (
                <FiTrash2 className="w-5 h-5" />
              )}
              <span>
                {isCleaning ? 'Cleaning...' : `Clean Up & Save ${formatBytes(analysis.savings.total_bytes)}`}
              </span>
            </motion.button>
          )}

          {/* Cleanup Result */}
          {cleanupResult && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="p-4 bg-green-50 dark:bg-green-900/20 rounded-xl border border-green-200 dark:border-green-800"
            >
              <div className="flex items-center space-x-2 mb-2">
                <FiCheck className="w-5 h-5 text-green-500" />
                <h4 className="font-medium text-green-800 dark:text-green-400">
                  Cleanup Completed
                </h4>
              </div>
              <p className="text-sm text-green-700 dark:text-green-300">
                Removed {cleanupResult.packages_removed} packages and saved {formatBytes(cleanupResult.total_savings)}
              </p>
            </motion.div>
          )}
        </div>
      ) : (
        <div className="h-32 flex items-center justify-center">
          <div className="text-center">
            <FiAlertTriangle className="w-8 h-8 mx-auto mb-2 text-gray-400" />
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Click "Analyze" to scan for cleanup opportunities
            </p>
          </div>
        </div>
      )}

      {/* Footer */}
      <div className="pt-4 border-t border-gray-200 dark:border-gray-700">
        <div className="text-xs text-gray-600 dark:text-gray-400 space-y-1">
          <p>• Duplicate versions are safe to remove (keeps latest)</p>
          <p>• Unused packages are packages not accessed in 30+ days</p>
          <p>• Cleanup is reversible - packages can be re-downloaded</p>
        </div>
      </div>
    </div>
  );
};

export default CleanupWidget;
