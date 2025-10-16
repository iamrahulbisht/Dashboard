import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import StatsCard from './StatsCard';
import RealtimeChart from './RealtimeChart';
import RecentFiles from './RecentFiles';
import PropTypes from 'prop-types';

const Dashboard = ({ socket, isConnected }) => {
  // Demo data - simulates real-time updates
  const [stats, setStats] = useState({
    hits: 1247,
    misses: 89,
    totalSize: 245,
    bandwidthSaved: 1890,
    recentFiles: [
      {
        url: 'https://registry.npmjs.org/react/-/react-18.2.0.tgz',
        size: 2450,
        timestamp: new Date(Date.now() - 2 * 60 * 1000).toISOString(),
        type: 'JS'
      },
      {
        url: 'https://registry.npmjs.org/lodash/-/lodash-4.17.21.tgz',
        size: 1200,
        timestamp: new Date(Date.now() - 5 * 60 * 1000).toISOString(),
        type: 'JS'
      },
      {
        url: 'https://registry.npmjs.org/express/-/express-4.18.2.tgz',
        size: 800,
        timestamp: new Date(Date.now() - 8 * 60 * 1000).toISOString(),
        type: 'JS'
      },
      {
        url: 'https://registry.npmjs.org/axios/-/axios-1.4.0.tgz',
        size: 650,
        timestamp: new Date(Date.now() - 12 * 60 * 1000).toISOString(),
        type: 'JS'
      },
      {
        url: 'https://registry.npmjs.org/moment/-/moment-2.29.4.tgz',
        size: 3200,
        timestamp: new Date(Date.now() - 15 * 60 * 1000).toISOString(),
        type: 'JS'
      }
    ],
    chartData: []
  });

  // Generate demo chart data
  useEffect(() => {
    const generateChartData = () => {
      const data = [];
      const now = new Date();
      
      for (let i = 59; i >= 0; i--) {
        const time = new Date(now.getTime() - i * 1000);
        data.push({
          time: time.toLocaleTimeString('en-US', { 
            hour: '2-digit', 
            minute: '2-digit', 
            second: '2-digit' 
          }),
          hits: Math.floor(Math.random() * 20) + 5,
          misses: Math.floor(Math.random() * 8) + 1,
          timestamp: time.toISOString()
        });
      }
      
      setStats(prev => ({ ...prev, chartData: data }));
    };

    generateChartData();
    
    // Update chart data every second for demo
    const interval = setInterval(() => {
      setStats(prev => {
        const newData = [...prev.chartData];
        newData.shift(); // Remove oldest
        
        const now = new Date();
        newData.push({
          time: now.toLocaleTimeString('en-US', { 
            hour: '2-digit', 
            minute: '2-digit', 
            second: '2-digit' 
          }),
          hits: Math.floor(Math.random() * 20) + 5,
          misses: Math.floor(Math.random() * 8) + 1,
          timestamp: now.toISOString()
        });
        
        return { ...prev, chartData: newData };
      });
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  // Update stats periodically for demo
  useEffect(() => {
    const interval = setInterval(() => {
      setStats(prev => ({
        ...prev,
        hits: prev.hits + Math.floor(Math.random() * 5) + 1,
        misses: prev.misses + Math.floor(Math.random() * 2),
        totalSize: prev.totalSize + Math.floor(Math.random() * 2),
        bandwidthSaved: prev.bandwidthSaved + Math.floor(Math.random() * 10) + 5
      }));
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  // Generate sparkline data for stats cards
  const generateSparklineData = (baseValue, variance) => {
    return Array.from({ length: 10 }, () => 
      baseValue + Math.floor(Math.random() * variance) - variance / 2
    );
  };

  return (
    <div className="max-w-7xl mx-auto space-y-8">
      {/* Stats Cards */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
      >
        <StatsCard
          title="Cache Hits"
          value={stats.hits.toLocaleString()}
          icon="🎯"
          color="green"
          trend="+12.5%"
          sparklineData={generateSparklineData(15, 8)}
        />
        <StatsCard
          title="Cache Misses"
          value={stats.misses.toLocaleString()}
          icon="❌"
          color="red"
          trend="-3.2%"
          sparklineData={generateSparklineData(5, 3)}
        />
        <StatsCard
          title="Total Size"
          value={`${stats.totalSize} MB`}
          icon="💾"
          color="blue"
          trend="+8.1%"
          sparklineData={generateSparklineData(200, 50)}
        />
        <StatsCard
          title="Bandwidth Saved"
          value={`${stats.bandwidthSaved} MB`}
          icon="🚀"
          color="purple"
          trend="+15.3%"
          sparklineData={generateSparklineData(1500, 200)}
        />
      </motion.div>

      {/* Chart Section */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.2 }}
        className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg border border-gray-200 dark:border-gray-700"
      >
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-bold text-gray-900 dark:text-white">
              Real-time Cache Performance
            </h2>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Live monitoring of cache hits and misses
            </p>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
            <span className="text-sm text-gray-600 dark:text-gray-400">Live</span>
          </div>
        </div>
        
        <RealtimeChart data={stats.chartData} />
      </motion.div>

      {/* Recent Files Section */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.4 }}
        className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg border border-gray-200 dark:border-gray-700"
      >
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-bold text-gray-900 dark:text-white">
              Recent Cached Files
            </h2>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Latest packages cached by the system
            </p>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
            <span className="text-sm text-gray-600 dark:text-gray-400">Updated</span>
          </div>
        </div>
        
        <RecentFiles files={stats.recentFiles} />
      </motion.div>
    </div>
  );
};

Dashboard.propTypes = {
  socket: PropTypes.object,
  isConnected: PropTypes.bool.isRequired
};

export default Dashboard;
