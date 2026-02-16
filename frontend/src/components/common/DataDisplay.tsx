/**
 * Data Display Component
 * Displays numerical sensor data with label and unit
 */

import React from 'react';
import './DataDisplay.css';

interface DataDisplayProps {
  label: string;
  value: number | string;
  unit?: string;
  size?: 'xs' | 'sm' | 'md' | 'lg';
  precision?: number;
  className?: string;
  trend?: 'up' | 'down' | 'stable';
}

export const DataDisplay: React.FC<DataDisplayProps> = ({
  label,
  value,
  unit,
  size = 'md',
  precision = 0,
  className = '',
  trend,
}) => {
  const formatValue = (val: number | string): string => {
    if (typeof val === 'number') {
      return val.toFixed(precision);
    }
    return val;
  };

  return (
    <div className={`data-display data-display--${size} ${className}`}>
      <div className="data-display__label">{label}</div>
      <div className="data-display__value-container">
        <span className="data-display__value data-value">{formatValue(value)}</span>
        {unit && <span className="data-display__unit">{unit}</span>}
        {trend && (
          <span className={`data-display__trend data-display__trend--${trend}`}>
            {trend === 'up' && '↑'}
            {trend === 'down' && '↓'}
            {trend === 'stable' && '→'}
          </span>
        )}
      </div>
    </div>
  );
};
