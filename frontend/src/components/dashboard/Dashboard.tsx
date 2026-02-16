/**
 * Main Dashboard Component
 * Displays all sensors and real-time data
 */

import React, { useEffect, useState } from 'react';
import { useAppStore } from '../../stores/useAppStore';
import { useWebSocket } from '../../hooks/useWebSocket';
import { apiClient } from '../../api/client';
import { SensorCard, Button } from '../common';
import { SensorDetail } from './SensorDetail';
import { SensorManagement } from './SensorManagement';
import type { Sensor, SensorReading, Location } from '../../types';
import './Dashboard.css';

export const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedSensor, setSelectedSensor] = useState<Sensor | null>(null);
  const [showManagement, setShowManagement] = useState(false);

  const sensors = useAppStore((state) => state.sensors);
  const locations = useAppStore((state) => state.locations);
  const latestReadings = useAppStore((state) => state.latestReadings);
  const wsConnected = useAppStore((state) => state.wsConnected);
  const setSensors = useAppStore((state) => state.setSensors);
  const setLocations = useAppStore((state) => state.setLocations);
  const updateLatestReading = useAppStore((state) => state.updateLatestReading);

  // Initialize WebSocket
  useWebSocket();

  // Load data function
  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Load locations
      const locationsData = await apiClient.getLocations();
      setLocations(locationsData);

      // Load sensors
      const sensorsData = await apiClient.getSensors();
      setSensors(sensorsData);

      // Load latest readings
      const readingsData = await apiClient.getLatestReadings();

      // Update store with latest readings
      if (Array.isArray(readingsData)) {
        readingsData.forEach((reading: SensorReading) => {
          updateLatestReading(reading.sensor_id, reading);
        });
      }

      setLoading(false);
    } catch (err) {
      console.error('Error loading dashboard data:', err);
      setError(err instanceof Error ? err.message : 'Failed to load data');
      setLoading(false);
    }
  };

  // Load initial data
  useEffect(() => {
    loadData();
  }, []);

  // Group sensors by location
  const sensorsByLocation = React.useMemo(() => {
    const groups: Record<number, Sensor[]> = {};

    sensors.forEach((sensor) => {
      if (!groups[sensor.location_id]) {
        groups[sensor.location_id] = [];
      }
      groups[sensor.location_id].push(sensor);
    });

    return groups;
  }, [sensors]);

  // Get location name by ID
  const getLocationName = (locationId: number): string => {
    const location = locations.find((loc) => loc.id === locationId);
    return location?.name || `Location ${locationId}`;
  };

  if (loading) {
    return (
      <div className="dashboard">
        <div className="dashboard__loading">
          <div className="loading-spinner"></div>
          <p>Loading sensors...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard">
        <div className="dashboard__error">
          <h2>Error Loading Dashboard</h2>
          <p>{error}</p>
          <button onClick={() => window.location.reload()}>Retry</button>
        </div>
      </div>
    );
  }

  if (sensors.length === 0) {
    return (
      <div className="dashboard">
        <div className="dashboard__empty">
          <h2>No Sensors Found</h2>
          <p>Add sensors to start monitoring air quality.</p>
          <Button variant="primary" onClick={() => setShowManagement(true)}>
            + Add Sensor
          </Button>
        </div>

        {/* Sensor Management Modal */}
        {showManagement && (
          <SensorManagement
            onClose={() => setShowManagement(false)}
            onUpdate={() => {
              setShowManagement(false);
              loadData();
            }}
          />
        )}
      </div>
    );
  }

  return (
    <div className="dashboard">
      {/* Header */}
      <div className="dashboard__header">
        <div className="dashboard__title">
          <h1>Air Quality Monitoring</h1>
          <p className="dashboard__subtitle">
            {sensors.length} sensor{sensors.length !== 1 ? 's' : ''} • {locations.length} location{locations.length !== 1 ? 's' : ''}
          </p>
        </div>
        <div className="dashboard__status">
          <div className={`ws-status ws-status--${wsConnected ? 'connected' : 'disconnected'}`}>
            <span className="ws-status__dot"></span>
            <span className="ws-status__text">
              {wsConnected ? 'Live Updates' : 'Disconnected'}
            </span>
          </div>
          <Button variant="secondary" onClick={() => setShowManagement(true)}>
            Manage
          </Button>
        </div>
      </div>

      {/* Sensors by Location */}
      <div className="dashboard__content">
        {Object.entries(sensorsByLocation).map(([locationId, locationSensors]) => (
          <div key={locationId} className="dashboard__location-group">
            <h2 className="dashboard__location-title">
              {getLocationName(parseInt(locationId))}
            </h2>
            <div className="dashboard__sensors-grid">
              {locationSensors.map((sensor) => (
                <SensorCard
                  key={sensor.id}
                  sensor={sensor}
                  reading={latestReadings.get(sensor.id)}
                  onClick={() => setSelectedSensor(sensor)}
                />
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Sensor Detail Modal */}
      {selectedSensor && (
        <SensorDetail sensor={selectedSensor} onClose={() => setSelectedSensor(null)} />
      )}

      {/* Sensor Management Modal */}
      {showManagement && (
        <SensorManagement
          onClose={() => setShowManagement(false)}
          onUpdate={() => {
            setShowManagement(false);
            loadData();
          }}
        />
      )}
    </div>
  );
};
