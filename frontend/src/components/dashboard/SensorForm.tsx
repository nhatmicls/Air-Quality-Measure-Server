/**
 * Sensor Form Component
 * Create or edit sensor
 */

import React, { useState } from 'react';
import { Button } from '../common';
import { apiClient } from '../../api/client';
import { useAppStore } from '../../stores/useAppStore';
import type { Sensor } from '../../types';
import './SensorForm.css';

interface SensorFormProps {
  sensor?: Sensor;
  onSuccess: () => void;
  onCancel: () => void;
}

export const SensorForm: React.FC<SensorFormProps> = ({
  sensor,
  onSuccess,
  onCancel,
}) => {
  const locations = useAppStore((state) => state.locations);

  const [formData, setFormData] = useState({
    name: sensor?.name || '',
    device_id: sensor?.device_id || '',
    location_id: sensor?.location_id?.toString() || '',
    model: sensor?.model || '',
    manufacturer: sensor?.manufacturer || '',
    firmware_version: sensor?.firmware_version || '',
    hardware_version: sensor?.hardware_version || '',
    notes: sensor?.notes || '',
  });

  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Sensor name is required';
    }

    if (!formData.device_id.trim()) {
      newErrors.device_id = 'Device ID is required';
    }

    if (!formData.location_id) {
      newErrors.location_id = 'Location is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validate()) {
      return;
    }

    setLoading(true);

    try {
      const deviceId = formData.device_id.trim();
      const payload = {
        name: formData.name.trim(),
        device_id: deviceId,
        mqtt_topic: `sensors/${deviceId}/#`,  // Auto-generated from device_id
        location_id: parseInt(formData.location_id),
        model: formData.model.trim() || undefined,
        manufacturer: formData.manufacturer.trim() || undefined,
        firmware_version: formData.firmware_version.trim() || undefined,
        hardware_version: formData.hardware_version.trim() || undefined,
        notes: formData.notes.trim() || undefined,
        is_active: true,
      };

      if (sensor) {
        await apiClient.updateSensor(sensor.id, payload);
      } else {
        await apiClient.createSensor(payload);
      }

      onSuccess();
    } catch (error) {
      console.error('Error saving sensor:', error);
      setErrors({ submit: error instanceof Error ? error.message : 'Failed to save sensor' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="sensor-form" onSubmit={handleSubmit}>
      <h3>{sensor ? 'Edit Sensor' : 'Add Sensor'}</h3>

      {/* Basic Info Grid */}
      <div className="form-grid">
        {/* Name */}
        <div className="form-group">
          <label htmlFor="name" className="form-label">
            Sensor Name *
          </label>
          <input
            id="name"
            type="text"
            className={`form-input ${errors.name ? 'form-input--error' : ''}`}
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            placeholder="e.g., Lobby Air Sensor"
          />
          {errors.name && <span className="form-error">{errors.name}</span>}
        </div>

        {/* Device ID */}
        <div className="form-group">
          <label htmlFor="device_id" className="form-label">
            Device ID *
          </label>
          <input
            id="device_id"
            type="text"
            className={`form-input ${errors.device_id ? 'form-input--error' : ''}`}
            value={formData.device_id}
            onChange={(e) => setFormData({ ...formData, device_id: e.target.value })}
            placeholder="e.g., AQS-001"
            disabled={!!sensor}
          />
          {errors.device_id && <span className="form-error">{errors.device_id}</span>}
        </div>
      </div>

      {/* Info: MQTT Topic auto-generated */}
      {formData.device_id && (
        <div className="form-info">
          <span className="form-info-label">MQTT Topic (auto-generated):</span>
          <code className="form-info-value">sensors/{formData.device_id}/#</code>
        </div>
      )}

      {/* Location */}
      <div className="form-group">
        <label htmlFor="location_id" className="form-label">
          Location *
        </label>
        <select
          id="location_id"
          className={`form-input form-select ${errors.location_id ? 'form-input--error' : ''}`}
          value={formData.location_id}
          onChange={(e) => setFormData({ ...formData, location_id: e.target.value })}
        >
          <option value="">Select a location...</option>
          {locations.map((location) => (
            <option key={location.id} value={location.id}>
              {location.name}
            </option>
          ))}
        </select>
        {errors.location_id && <span className="form-error">{errors.location_id}</span>}
      </div>

      {/* Hardware Details Grid */}
      <div className="form-grid">
        <div className="form-group">
          <label htmlFor="manufacturer" className="form-label">
            Manufacturer
          </label>
          <input
            id="manufacturer"
            type="text"
            className="form-input"
            value={formData.manufacturer}
            onChange={(e) => setFormData({ ...formData, manufacturer: e.target.value })}
            placeholder="e.g., Sensirion"
          />
        </div>

        <div className="form-group">
          <label htmlFor="model" className="form-label">
            Model
          </label>
          <input
            id="model"
            type="text"
            className="form-input"
            value={formData.model}
            onChange={(e) => setFormData({ ...formData, model: e.target.value })}
            placeholder="e.g., SPS30"
          />
        </div>
      </div>

      {/* Version Grid */}
      <div className="form-grid">
        <div className="form-group">
          <label htmlFor="firmware_version" className="form-label">
            Firmware Version
          </label>
          <input
            id="firmware_version"
            type="text"
            className="form-input"
            value={formData.firmware_version}
            onChange={(e) => setFormData({ ...formData, firmware_version: e.target.value })}
            placeholder="e.g., 1.0.0"
          />
        </div>

        <div className="form-group">
          <label htmlFor="hardware_version" className="form-label">
            Hardware Version
          </label>
          <input
            id="hardware_version"
            type="text"
            className="form-input"
            value={formData.hardware_version}
            onChange={(e) => setFormData({ ...formData, hardware_version: e.target.value })}
            placeholder="e.g., v2.1"
          />
        </div>
      </div>

      {/* Notes */}
      <div className="form-group">
        <label htmlFor="notes" className="form-label">
          Notes
        </label>
        <textarea
          id="notes"
          className="form-input form-textarea"
          value={formData.notes}
          onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
          placeholder="Additional notes about this sensor"
          rows={3}
        />
      </div>

      {/* Submit Error */}
      {errors.submit && (
        <div className="form-error form-error--submit">{errors.submit}</div>
      )}

      {/* Actions */}
      <div className="form-actions">
        <Button type="button" variant="secondary" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit" variant="primary" loading={loading}>
          {sensor ? 'Update' : 'Create'} Sensor
        </Button>
      </div>
    </form>
  );
};
