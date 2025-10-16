import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { LineChart, Line, ResponsiveContainer } from 'recharts';
import PropTypes from 'prop-types';

const StatsCard = ({ title, value, icon, color, trend, sparklineData = [] }) => {
  const [displayValue, setDisplayValue] = useState(0);

  // Color configurations
  const colorConfig = {
    green: {
      bg: 'bg-green-50 dark:bg-green-900/20',
      text: 'text-green-600 dark:text-green-400',
      border: 'border-green-200 dark:border-green-800',
      sparkline: '#10b981'
    },
    red: {
      bg: 'bg-red-50 dark:bg-red-900/20',
      text: 'text-red-600 dark:text-red-400',
      border: 'border-red-200 dark:border-red-800',
      sparkline: '#ef4444'
    },
    blue: {
      bg: 'bg-blue-50 dark:bg-blue-900/20',
      text: 'text-blue-600 dark:text-blue-400',
      border: 'border-blue-200 dark:border-blue-800',
      sparkline: '#3b82f6'
    },
    purple: {
      bg: 'bg-purple-50 dark:bg-purple-900/20',
      text: 'text-purple-600 dark:text-purple-400',
      border: 'border-purple-200 dark:border-purple-800',
      sparkline: '#8b5cf6'
    }
  };

  const config = colorConfig[color] || colorConfig.blue;

  // Animate number counting
  useEffect(() => {
    const numericValue = parseFloat(value.replace(/[^\d.-]/g, ''));
    if (isNaN(numericValue)) {
      setDisplayValue(value);
      return;
    }

    const duration = 1500;
    const steps = 60;
    const increment = numericValue / steps;
    let current = 0;

    const timer = setInterval(() => {
      current += increment;
      if (current >= numericValue) {
        setDisplayValue(numericValue);
        clearInterval(timer);
      } else {
        setDisplayValue(Math.floor(current));
      }
    }, duration / steps);

    return () => clearInterval(timer);
  }, [value]);

  // Format display value
  const formatDisplayValue = () => {
    if (typeof displayValue === 'string') return displayValue;
    if (value.includes('%')) return `${displayValue}%`;
    if (value.includes('B') || value.includes('KB') || value.includes('MB') || value.includes('GB')) {
      return value; // Keep original format for bytes
    }
    return displayValue.toLocaleString();
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -5 }}
      transition={{ duration: 0.3 }}
      className={`relative overflow-hidden rounded-2xl p-6 border-2 ${config.bg} ${config.border} hover-lift group`}
    >
      {/* Background Pattern */}
      <div className="absolute inset-0 opacity-5">
        <div className="absolute inset-0 bg-gradient-to-br from-transparent via-white to-transparent dark:via-gray-600"></div>
      </div>

      {/* Content */}
      <div className="relative z-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <div className={`p-3 rounded-xl ${config.bg} ${config.border} border`}>
            <span className="text-2xl">{icon}</span>
          </div>
          <div className="text-right">
            <div className={`text-sm font-medium ${config.text}`}>
              {trend}
            </div>
            <div className="text-xs text-gray-500 dark:text-gray-400">
              vs last hour
            </div>
          </div>
        </div>

        {/* Title */}
        <h3 className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
          {title}
        </h3>

        {/* Value */}
        <motion.div
          key={displayValue}
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ duration: 0.3 }}
          className={`text-3xl font-bold ${config.text} mb-4`}
        >
          {formatDisplayValue()}
        </motion.div>

        {/* Sparkline Chart */}
        {sparklineData.length > 0 && (
          <div className="h-12 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={sparklineData.map((value, index) => ({ value, index }))}>
                <Line
                  type="monotone"
                  dataKey="value"
                  stroke={config.sparkline}
                  strokeWidth={2}
                  dot={false}
                  strokeDasharray="0"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Hover Effect */}
      <motion.div
        className="absolute inset-0 bg-gradient-to-r from-transparent via-white/10 to-transparent dark:via-gray-400/10"
        initial={{ x: '-100%' }}
        whileHover={{ x: '100%' }}
        transition={{ duration: 0.6 }}
      />
    </motion.div>
  );
};

StatsCard.propTypes = {
  title: PropTypes.string.isRequired,
  value: PropTypes.string.isRequired,
  icon: PropTypes.string.isRequired,
  color: PropTypes.oneOf(['green', 'red', 'blue', 'purple']).isRequired,
  trend: PropTypes.string,
  sparklineData: PropTypes.arrayOf(PropTypes.number)
};

export default StatsCard;

