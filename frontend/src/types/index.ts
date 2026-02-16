/**
 * TypeScript type definitions
 */

export interface Location {
  id: number;
  name: string;
  description?: string;
  latitude?: number;
  longitude?: number;
  altitude?: number;
  floor_number?: number;
  room_number?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Sensor {
  id: number;
  device_id: string;
  name: string;
  model?: string;
  manufacturer?: string;
  location_id: number;
  mqtt_topic: string;
  calibration_data?: Record<string, any>;
  is_active: boolean;
  is_online: boolean;
  firmware_version?: string;
  hardware_version?: string;
  notes?: string;
  last_seen_at?: string;
  created_at: string;
  updated_at: string;
}

export interface SensorReading {
  timestamp: string;
  sensor_id: number;
  pm25?: number;
  pm10?: number;
  pm1?: number;
  temperature?: number;
  humidity?: number;
  pressure?: number;
  co2?: number;
  co?: number;
  no2?: number;
  o3?: number;
  so2?: number;
  voc?: number;
  aqi?: number;
  aqi_category?: string;
  battery_level?: number;
  signal_strength?: number;
}

export interface AQIInfo {
  aqi: number;
  category: string;
  color: string;
  pollutant: string;
  concentration: number;
}

export type AQICategory =
  | 'Good'
  | 'Moderate'
  | 'Unhealthy for Sensitive Groups'
  | 'Unhealthy'
  | 'Very Unhealthy'
  | 'Hazardous';

export const AQI_COLORS: Record<string, string> = {
  Good: '#00E400',
  Moderate: '#FFFF00',
  'Unhealthy for Sensitive Groups': '#FF7E00',
  Unhealthy: '#FF0000',
  'Very Unhealthy': '#8F3F97',
  Hazardous: '#7E0023',
};
