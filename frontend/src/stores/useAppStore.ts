/**
 * Global application state using Zustand
 */

import { create } from 'zustand';
import type { Sensor, SensorReading, Location } from '../types';

interface AppState {
  // Sensors
  sensors: Sensor[];
  setSensors: (sensors: Sensor[]) => void;
  addSensor: (sensor: Sensor) => void;
  updateSensor: (id: number, sensor: Partial<Sensor>) => void;
  removeSensor: (id: number) => void;

  // Locations
  locations: Location[];
  setLocations: (locations: Location[]) => void;

  // Latest readings
  latestReadings: Map<number, SensorReading>;
  updateLatestReading: (sensorId: number, reading: SensorReading) => void;

  // WebSocket connection status
  wsConnected: boolean;
  setWsConnected: (connected: boolean) => void;

  // Selected sensor for detail view
  selectedSensorId: number | null;
  setSelectedSensorId: (id: number | null) => void;

  // Theme
  darkMode: boolean;
  toggleDarkMode: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  // Sensors
  sensors: [],
  setSensors: (sensors) => set({ sensors }),
  addSensor: (sensor) =>
    set((state) => ({ sensors: [...state.sensors, sensor] })),
  updateSensor: (id, updatedSensor) =>
    set((state) => ({
      sensors: state.sensors.map((s) =>
        s.id === id ? { ...s, ...updatedSensor } : s
      ),
    })),
  removeSensor: (id) =>
    set((state) => ({ sensors: state.sensors.filter((s) => s.id !== id) })),

  // Locations
  locations: [],
  setLocations: (locations) => set({ locations }),

  // Latest readings
  latestReadings: new Map(),
  updateLatestReading: (sensorId, reading) =>
    set((state) => {
      const newMap = new Map(state.latestReadings);
      newMap.set(sensorId, reading);
      return { latestReadings: newMap };
    }),

  // WebSocket
  wsConnected: false,
  setWsConnected: (connected) => set({ wsConnected: connected }),

  // Selected sensor
  selectedSensorId: null,
  setSelectedSensorId: (id) => set({ selectedSensorId: id }),

  // Theme
  darkMode: true,
  toggleDarkMode: () => set((state) => ({ darkMode: !state.darkMode })),
}));
