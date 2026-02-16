/**
 * API Client
 * Handles all HTTP requests to the backend API
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const API_V1 = `${API_BASE_URL}/api/v1`;

interface ApiError {
  detail: string;
}

class ApiClient {
  private async request<T>(
    endpoint: string,
    options?: RequestInit
  ): Promise<T> {
    const url = `${API_V1}${endpoint}`;

    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options?.headers,
        },
      });

      if (!response.ok) {
        const error: ApiError = await response.json().catch(() => ({
          detail: response.statusText,
        }));
        throw new Error(error.detail || `HTTP ${response.status}`);
      }

      return response.json();
    } catch (error) {
      console.error(`API Error (${endpoint}):`, error);
      throw error;
    }
  }

  // Locations
  async getLocations() {
    return this.request('/locations');
  }

  async getLocation(id: number) {
    return this.request(`/locations/${id}`);
  }

  async createLocation(data: any) {
    return this.request('/locations', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateLocation(id: number, data: any) {
    return this.request(`/locations/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  }

  async deleteLocation(id: number) {
    return this.request(`/locations/${id}`, { method: 'DELETE' });
  }

  // Sensors
  async getSensors(params?: {
    location_id?: number;
    active_only?: boolean;
    online_only?: boolean;
  }) {
    const query = new URLSearchParams(
      params as Record<string, string>
    ).toString();
    return this.request(`/sensors${query ? `?${query}` : ''}`);
  }

  async getSensor(id: number) {
    return this.request(`/sensors/${id}`);
  }

  async createSensor(data: any) {
    return this.request('/sensors', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateSensor(id: number, data: any) {
    return this.request(`/sensors/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  }

  async deleteSensor(id: number) {
    return this.request(`/sensors/${id}`, { method: 'DELETE' });
  }

  // Readings
  async getReadings(params?: {
    sensor_id?: number;
    start_time?: string;
    end_time?: string;
    limit?: number;
  }) {
    const query = new URLSearchParams(
      params as Record<string, string>
    ).toString();
    return this.request(`/readings${query ? `?${query}` : ''}`);
  }

  async getLatestReadings(sensor_id?: number) {
    const query = sensor_id ? `?sensor_id=${sensor_id}` : '';
    return this.request(`/readings/latest${query}`);
  }

  async getHourlyAggregates(params?: {
    sensor_id?: number;
    start_time?: string;
    end_time?: string;
    limit?: number;
  }) {
    const query = new URLSearchParams(
      params as Record<string, string>
    ).toString();
    return this.request(`/readings/hourly${query ? `?${query}` : ''}`);
  }

  async getDailyAggregates(params?: {
    sensor_id?: number;
    start_time?: string;
    end_time?: string;
    limit?: number;
  }) {
    const query = new URLSearchParams(
      params as Record<string, string>
    ).toString();
    return this.request(`/readings/daily${query ? `?${query}` : ''}`);
  }

  // Health check
  async getHealth() {
    return this.request('/status');
  }
}

export const apiClient = new ApiClient();
export default apiClient;
