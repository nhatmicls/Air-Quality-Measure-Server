/**
 * Sensor Card Component
 * Displays sensor information and latest readings
 */

import React from 'react';
import type { Sensor, SensorReading } from '../../types';
import { AQIIndicator } from './AQIIndicator';
import { DataDisplay } from './DataDisplay';
import './SensorCard.css';

interface SensorCardProps {
  sensor: Sensor;
  reading?: SensorReading;
  onClick?: () => void;
  className?: string;
}

export const SensorCard: React.FC<SensorCardProps> = ({
  sensor,
  reading,
  onClick,
  className = '',
}) => {
  const isOnline = sensor.is_online;
  const hasData = reading !== undefined;

  return (
    <div
      className={`sensor-card ${onClick ? 'sensor-card--clickable' : ''} ${className}`}
      onClick={onClick}
    >
      {/* Header */}
      <div className="sensor-card__header">
        <div className="sensor-card__title">
          <h3>{sensor.name}</h3>
          <span className="sensor-card__device-id">{sensor.device_id}</span>
        </div>
        <div className="sensor-card__status">
          <span className={`status-badge status-badge--${isOnline ? 'online' : 'offline'}`}>
            {isOnline ? 'ONLINE' : 'OFFLINE'}
          </span>
        </div>
      </div>

      {/* AQI */}
      {hasData && reading.aqi !== undefined && reading.aqi_category && (
        <div className="sensor-card__aqi">
          <AQIIndicator
            aqi={reading.aqi}
            category={reading.aqi_category as any}
            size="lg"
          />
        </div>
      )}

      {/* Readings Grid */}
      {hasData && (
        <div className="sensor-card__readings">
          {reading.pm25 !== undefined && (
            <DataDisplay
              label="PM2.5"
              value={reading.pm25}
              unit="μg/m³"
              size="sm"
            />
          )}
          {reading.pm10 !== undefined && (
            <DataDisplay
              label="PM10"
              value={reading.pm10}
              unit="μg/m³"
              size="sm"
            />
          )}
          {reading.temperature !== undefined && (
            <DataDisplay
              label="Temperature"
              value={reading.temperature}
              unit="°C"
              size="sm"
              precision={1}
            />
          )}
          {reading.humidity !== undefined && (
            <DataDisplay
              label="Humidity"
              value={reading.humidity}
              unit="%"
              size="sm"
              precision={1}
            />
          )}
          {reading.co2 !== undefined && (
            <DataDisplay
              label="CO₂"
              value={reading.co2}
              unit="ppm"
              size="sm"
            />
          )}
          {reading.voc !== undefined && (
            <DataDisplay
              label="VOC"
              value={reading.voc}
              unit="ppb"
              size="sm"
            />
          )}
        </div>
      )}

      {/* No Data State */}
      {!hasData && (
        <div className="sensor-card__no-data">
          <span>No recent data</span>
        </div>
      )}

      {/* Footer */}
      {hasData && reading.timestamp && (
        <div className="sensor-card__footer">
          <span className="sensor-card__timestamp">
            Last update: {new Date(reading.timestamp).toLocaleString()}
          </span>
        </div>
      )}
    </div>
  );
};
