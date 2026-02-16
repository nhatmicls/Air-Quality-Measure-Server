/**
 * Location Form Component
 * Create or edit location
 */

import React, { useState } from 'react';
import { Button } from '../common';
import { apiClient } from '../../api/client';
import type { Location } from '../../types';
import './LocationForm.css';

interface LocationFormProps {
  location?: Location;
  onSuccess: () => void;
  onCancel: () => void;
}

export const LocationForm: React.FC<LocationFormProps> = ({
  location,
  onSuccess,
  onCancel,
}) => {
  const [formData, setFormData] = useState({
    name: location?.name || '',
    description: location?.description || '',
    latitude: location?.latitude?.toString() || '',
    longitude: location?.longitude?.toString() || '',
    altitude: location?.altitude?.toString() || '',
    floor_number: location?.floor_number?.toString() || '',
    room_number: location?.room_number || '',
  });

  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Location name is required';
    }

    if (formData.latitude && isNaN(parseFloat(formData.latitude))) {
      newErrors.latitude = 'Must be a valid number';
    }

    if (formData.longitude && isNaN(parseFloat(formData.longitude))) {
      newErrors.longitude = 'Must be a valid number';
    }

    if (formData.altitude && isNaN(parseFloat(formData.altitude))) {
      newErrors.altitude = 'Must be a valid number';
    }

    if (formData.floor_number && isNaN(parseInt(formData.floor_number))) {
      newErrors.floor_number = 'Must be a valid integer';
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
      const payload = {
        name: formData.name.trim(),
        description: formData.description.trim() || undefined,
        latitude: formData.latitude ? parseFloat(formData.latitude) : undefined,
        longitude: formData.longitude ? parseFloat(formData.longitude) : undefined,
        altitude: formData.altitude ? parseFloat(formData.altitude) : undefined,
        floor_number: formData.floor_number ? parseInt(formData.floor_number) : undefined,
        room_number: formData.room_number.trim() || undefined,
        is_active: true,
      };

      if (location) {
        await apiClient.updateLocation(location.id, payload);
      } else {
        await apiClient.createLocation(payload);
      }

      onSuccess();
    } catch (error) {
      console.error('Error saving location:', error);
      setErrors({ submit: error instanceof Error ? error.message : 'Failed to save location' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="location-form" onSubmit={handleSubmit}>
      <h3>{location ? 'Edit Location' : 'Add Location'}</h3>

      {/* Name */}
      <div className="form-group">
        <label htmlFor="name" className="form-label">
          Location Name *
        </label>
        <input
          id="name"
          type="text"
          className={`form-input ${errors.name ? 'form-input--error' : ''}`}
          value={formData.name}
          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          placeholder="e.g., Building A - 3rd Floor"
        />
        {errors.name && <span className="form-error">{errors.name}</span>}
      </div>

      {/* Description */}
      <div className="form-group">
        <label htmlFor="description" className="form-label">
          Description
        </label>
        <textarea
          id="description"
          className="form-input form-textarea"
          value={formData.description}
          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
          placeholder="Additional details about this location"
          rows={3}
        />
      </div>

      {/* Coordinates Grid */}
      <div className="form-grid">
        <div className="form-group">
          <label htmlFor="latitude" className="form-label">
            Latitude
          </label>
          <input
            id="latitude"
            type="text"
            className={`form-input ${errors.latitude ? 'form-input--error' : ''}`}
            value={formData.latitude}
            onChange={(e) => setFormData({ ...formData, latitude: e.target.value })}
            placeholder="e.g., 40.7128"
          />
          {errors.latitude && <span className="form-error">{errors.latitude}</span>}
        </div>

        <div className="form-group">
          <label htmlFor="longitude" className="form-label">
            Longitude
          </label>
          <input
            id="longitude"
            type="text"
            className={`form-input ${errors.longitude ? 'form-input--error' : ''}`}
            value={formData.longitude}
            onChange={(e) => setFormData({ ...formData, longitude: e.target.value })}
            placeholder="e.g., -74.0060"
          />
          {errors.longitude && <span className="form-error">{errors.longitude}</span>}
        </div>

        <div className="form-group">
          <label htmlFor="altitude" className="form-label">
            Altitude (m)
          </label>
          <input
            id="altitude"
            type="text"
            className={`form-input ${errors.altitude ? 'form-input--error' : ''}`}
            value={formData.altitude}
            onChange={(e) => setFormData({ ...formData, altitude: e.target.value })}
            placeholder="e.g., 10"
          />
          {errors.altitude && <span className="form-error">{errors.altitude}</span>}
        </div>
      </div>

      {/* Building Info Grid */}
      <div className="form-grid">
        <div className="form-group">
          <label htmlFor="floor_number" className="form-label">
            Floor Number
          </label>
          <input
            id="floor_number"
            type="text"
            className={`form-input ${errors.floor_number ? 'form-input--error' : ''}`}
            value={formData.floor_number}
            onChange={(e) => setFormData({ ...formData, floor_number: e.target.value })}
            placeholder="e.g., 3"
          />
          {errors.floor_number && <span className="form-error">{errors.floor_number}</span>}
        </div>

        <div className="form-group">
          <label htmlFor="room_number" className="form-label">
            Room Number
          </label>
          <input
            id="room_number"
            type="text"
            className="form-input"
            value={formData.room_number}
            onChange={(e) => setFormData({ ...formData, room_number: e.target.value })}
            placeholder="e.g., 301A"
          />
        </div>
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
          {location ? 'Update' : 'Create'} Location
        </Button>
      </div>
    </form>
  );
};
