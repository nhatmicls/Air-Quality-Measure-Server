/**
 * Sensor Management Modal
 * Manage sensors and locations with tabs
 */

import React, { useState } from 'react';
import { useAppStore } from '../../stores/useAppStore';
import { apiClient } from '../../api/client';
import { Button } from '../common';
import { SensorForm } from './SensorForm';
import { LocationForm } from './LocationForm';
import type { Sensor, Location } from '../../types';
import './SensorManagement.css';

interface SensorManagementProps {
  onClose: () => void;
  onUpdate: () => void;
}

type Tab = 'sensors' | 'locations';
type Mode = 'list' | 'add' | 'edit';

export const SensorManagement: React.FC<SensorManagementProps> = ({
  onClose,
  onUpdate,
}) => {
  const [activeTab, setActiveTab] = useState<Tab>('sensors');
  const [mode, setMode] = useState<Mode>('list');
  const [selectedSensor, setSelectedSensor] = useState<Sensor | null>(null);
  const [selectedLocation, setSelectedLocation] = useState<Location | null>(null);

  const sensors = useAppStore((state) => state.sensors);
  const locations = useAppStore((state) => state.locations);

  const handleAddClick = () => {
    setMode('add');
    setSelectedSensor(null);
    setSelectedLocation(null);
  };

  const handleEditSensor = (sensor: Sensor) => {
    setMode('edit');
    setSelectedSensor(sensor);
  };

  const handleEditLocation = (location: Location) => {
    setMode('edit');
    setSelectedLocation(location);
  };

  const handleDeleteSensor = async (sensor: Sensor) => {
    if (!confirm(`Delete sensor "${sensor.name}"? This action cannot be undone.`)) {
      return;
    }

    try {
      await apiClient.deleteSensor(sensor.id);
      onUpdate();
    } catch (error) {
      console.error('Error deleting sensor:', error);
      alert(error instanceof Error ? error.message : 'Failed to delete sensor');
    }
  };

  const handleDeleteLocation = async (location: Location) => {
    if (!confirm(`Delete location "${location.name}"? This action cannot be undone.`)) {
      return;
    }

    try {
      await apiClient.deleteLocation(location.id);
      onUpdate();
    } catch (error) {
      console.error('Error deleting location:', error);
      alert(error instanceof Error ? error.message : 'Failed to delete location');
    }
  };

  const handleFormSuccess = () => {
    setMode('list');
    setSelectedSensor(null);
    setSelectedLocation(null);
    onUpdate();
  };

  const handleFormCancel = () => {
    setMode('list');
    setSelectedSensor(null);
    setSelectedLocation(null);
  };

  return (
    <div className="management-overlay" onClick={onClose}>
      <div className="management-modal" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="management-header">
          <h2>Manage System</h2>
          <Button variant="ghost" onClick={onClose}>
            ✕
          </Button>
        </div>

        {/* Tabs */}
        <div className="management-tabs">
          <button
            className={`management-tab ${activeTab === 'sensors' ? 'management-tab--active' : ''}`}
            onClick={() => {
              setActiveTab('sensors');
              setMode('list');
            }}
          >
            Sensors ({sensors.length})
          </button>
          <button
            className={`management-tab ${activeTab === 'locations' ? 'management-tab--active' : ''}`}
            onClick={() => {
              setActiveTab('locations');
              setMode('list');
            }}
          >
            Locations ({locations.length})
          </button>
        </div>

        {/* Content */}
        <div className="management-content">
          {/* Sensors Tab */}
          {activeTab === 'sensors' && (
            <>
              {mode === 'list' && (
                <div className="management-list">
                  <div className="management-list-header">
                    <h3>Sensors</h3>
                    <Button size="sm" variant="primary" onClick={handleAddClick}>
                      + Add Sensor
                    </Button>
                  </div>

                  {sensors.length === 0 ? (
                    <div className="management-empty">
                      <p>No sensors found. Add your first sensor to get started.</p>
                    </div>
                  ) : (
                    <div className="management-items">
                      {sensors.map((sensor) => (
                        <div key={sensor.id} className="management-item">
                          <div className="management-item-info">
                            <h4>{sensor.name}</h4>
                            <p className="management-item-detail">{sensor.device_id}</p>
                            <p className="management-item-meta">
                              Location ID: {sensor.location_id} • {sensor.mqtt_topic}
                            </p>
                          </div>
                          <div className="management-item-actions">
                            <Button
                              size="sm"
                              variant="secondary"
                              onClick={() => handleEditSensor(sensor)}
                            >
                              Edit
                            </Button>
                            <Button
                              size="sm"
                              variant="danger"
                              onClick={() => handleDeleteSensor(sensor)}
                            >
                              Delete
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {(mode === 'add' || mode === 'edit') && (
                <SensorForm
                  sensor={selectedSensor || undefined}
                  onSuccess={handleFormSuccess}
                  onCancel={handleFormCancel}
                />
              )}
            </>
          )}

          {/* Locations Tab */}
          {activeTab === 'locations' && (
            <>
              {mode === 'list' && (
                <div className="management-list">
                  <div className="management-list-header">
                    <h3>Locations</h3>
                    <Button size="sm" variant="primary" onClick={handleAddClick}>
                      + Add Location
                    </Button>
                  </div>

                  {locations.length === 0 ? (
                    <div className="management-empty">
                      <p>No locations found. Add your first location to get started.</p>
                    </div>
                  ) : (
                    <div className="management-items">
                      {locations.map((location) => (
                        <div key={location.id} className="management-item">
                          <div className="management-item-info">
                            <h4>{location.name}</h4>
                            {location.description && (
                              <p className="management-item-detail">{location.description}</p>
                            )}
                            <p className="management-item-meta">
                              {location.latitude && location.longitude
                                ? `${location.latitude}, ${location.longitude}`
                                : 'No coordinates'}
                              {location.floor_number &&
                                ` • Floor ${location.floor_number}`}
                              {location.room_number && ` • Room ${location.room_number}`}
                            </p>
                          </div>
                          <div className="management-item-actions">
                            <Button
                              size="sm"
                              variant="secondary"
                              onClick={() => handleEditLocation(location)}
                            >
                              Edit
                            </Button>
                            <Button
                              size="sm"
                              variant="danger"
                              onClick={() => handleDeleteLocation(location)}
                            >
                              Delete
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {(mode === 'add' || mode === 'edit') && (
                <LocationForm
                  location={selectedLocation || undefined}
                  onSuccess={handleFormSuccess}
                  onCancel={handleFormCancel}
                />
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};
