/**
 * Sensor Detail Modal
 * Displays detailed sensor information and charts
 */

import React, { useState } from 'react';
import { useAppStore } from '../../stores/useAppStore';
import { AQIIndicator, DataDisplay, Button } from '../common';
import { SensorChart } from './SensorChart';
import type { Sensor } from '../../types';
import './SensorDetail.css';

interface SensorDetailProps {
  sensor: Sensor;
  onClose: () => void;
}

export const SensorDetail: React.FC<SensorDetailProps> = ({ sensor, onClose }) => {
  const [timeRange, setTimeRange] = useState<'1h' | '24h' | '7d' | '30d'>('24h');
  const latestReadings = useAppStore((state) => state.latestReadings);
  const locations = useAppStore((state) => state.locations);

  const reading = latestReadings.get(sensor.id);
  const location = locations.find((loc) => loc.id === sensor.location_id);

  return (
    <div className="sensor-detail-overlay" onClick={onClose}>
      <div className="sensor-detail" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="sensor-detail__header">
          <div>
            <h2>{sensor.name}</h2>
            <p className="sensor-detail__subtitle">
              {sensor.device_id} • {location?.name || `Location ${sensor.location_id}`}
            </p>
          </div>
          <Button variant="ghost" onClick={onClose}>
            ✕
          </Button>
        </div>

        {/* Current Readings */}
        {reading && (
          <div className="sensor-detail__current">
            <h3>Current Readings</h3>
            <div className="sensor-detail__current-grid">
              {/* AQI */}
              {reading.aqi !== undefined && reading.aqi_category && (
                <div className="sensor-detail__aqi-section">
                  <AQIIndicator
                    aqi={reading.aqi}
                    category={reading.aqi_category as any}
                    size="xl"
                  />
                </div>
              )}

              {/* Other metrics */}
              <div className="sensor-detail__metrics-grid">
                {reading.pm25 !== undefined && (
                  <DataDisplay label="PM2.5" value={reading.pm25} unit="μg/m³" size="md" />
                )}
                {reading.pm10 !== undefined && (
                  <DataDisplay label="PM10" value={reading.pm10} unit="μg/m³" size="md" />
                )}
                {reading.temperature !== undefined && (
                  <DataDisplay
                    label="Temperature"
                    value={reading.temperature}
                    unit="°C"
                    size="md"
                    precision={1}
                  />
                )}
                {reading.humidity !== undefined && (
                  <DataDisplay
                    label="Humidity"
                    value={reading.humidity}
                    unit="%"
                    size="md"
                    precision={1}
                  />
                )}
                {reading.co2 !== undefined && (
                  <DataDisplay label="CO₂" value={reading.co2} unit="ppm" size="md" />
                )}
                {reading.voc !== undefined && (
                  <DataDisplay label="VOC" value={reading.voc} unit="ppb" size="md" />
                )}
                {reading.pressure !== undefined && (
                  <DataDisplay
                    label="Pressure"
                    value={reading.pressure}
                    unit="hPa"
                    size="md"
                    precision={1}
                  />
                )}
              </div>
            </div>
          </div>
        )}

        {/* Time Range Selector */}
        <div className="sensor-detail__time-selector">
          <h3>Historical Data</h3>
          <div className="time-range-buttons">
            <Button
              size="sm"
              variant={timeRange === '1h' ? 'primary' : 'secondary'}
              onClick={() => setTimeRange('1h')}
            >
              1H
            </Button>
            <Button
              size="sm"
              variant={timeRange === '24h' ? 'primary' : 'secondary'}
              onClick={() => setTimeRange('24h')}
            >
              24H
            </Button>
            <Button
              size="sm"
              variant={timeRange === '7d' ? 'primary' : 'secondary'}
              onClick={() => setTimeRange('7d')}
            >
              7D
            </Button>
            <Button
              size="sm"
              variant={timeRange === '30d' ? 'primary' : 'secondary'}
              onClick={() => setTimeRange('30d')}
            >
              30D
            </Button>
          </div>
        </div>

        {/* Charts */}
        <div className="sensor-detail__charts">
          <SensorChart sensorId={sensor.id} metric="pm25" timeRange={timeRange} />
          <SensorChart sensorId={sensor.id} metric="pm10" timeRange={timeRange} />
          {reading?.temperature !== undefined && (
            <SensorChart sensorId={sensor.id} metric="temperature" timeRange={timeRange} />
          )}
          {reading?.humidity !== undefined && (
            <SensorChart sensorId={sensor.id} metric="humidity" timeRange={timeRange} />
          )}
          {reading?.co2 !== undefined && (
            <SensorChart sensorId={sensor.id} metric="co2" timeRange={timeRange} />
          )}
        </div>

        {/* Sensor Info */}
        <div className="sensor-detail__info">
          <h3>Sensor Information</h3>
          <div className="sensor-detail__info-grid">
            <div className="info-item">
              <span className="info-label">Device ID</span>
              <span className="info-value">{sensor.device_id}</span>
            </div>
            <div className="info-item">
              <span className="info-label">MQTT Topic</span>
              <span className="info-value">{sensor.mqtt_topic}</span>
            </div>
            {sensor.model && (
              <div className="info-item">
                <span className="info-label">Model</span>
                <span className="info-value">{sensor.model}</span>
              </div>
            )}
            {sensor.manufacturer && (
              <div className="info-item">
                <span className="info-label">Manufacturer</span>
                <span className="info-value">{sensor.manufacturer}</span>
              </div>
            )}
            {sensor.firmware_version && (
              <div className="info-item">
                <span className="info-label">Firmware</span>
                <span className="info-value">{sensor.firmware_version}</span>
              </div>
            )}
            {sensor.last_seen_at && (
              <div className="info-item">
                <span className="info-label">Last Seen</span>
                <span className="info-value">
                  {new Date(sensor.last_seen_at).toLocaleString()}
                </span>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
