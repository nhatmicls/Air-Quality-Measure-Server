/**
 * AQI Indicator Component
 * Displays AQI value with EPA color-coding
 */

import React from 'react';
import type { AQICategory } from '../../types';
import { AQI_COLORS } from '../../types';
import './AQIIndicator.css';

interface AQIIndicatorProps {
  aqi: number;
  category: AQICategory;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  showLabel?: boolean;
  className?: string;
}

export const AQIIndicator: React.FC<AQIIndicatorProps> = ({
  aqi,
  category,
  size = 'md',
  showLabel = true,
  className = '',
}) => {
  const color = AQI_COLORS[category] || '#808080';

  return (
    <div className={`aqi-indicator aqi-indicator--${size} ${className}`}>
      <div
        className="aqi-indicator__value"
        style={{ backgroundColor: color }}
        data-category={category}
      >
        <span className="data-value">{aqi}</span>
      </div>
      {showLabel && (
        <div className="aqi-indicator__label">
          <span className="aqi-indicator__category">{category}</span>
          <span className="aqi-indicator__text">AQI</span>
        </div>
      )}
    </div>
  );
};
