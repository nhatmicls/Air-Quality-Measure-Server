/**
 * API client for device registration endpoints
 */

import type { DeviceRegistration, ApprovalResponse, RegistrationListResponse } from '../types/device-registration';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export const deviceRegistrationApi = {
  /**
   * List all device registrations with optional filtering
   */
  async listRegistrations(
    status?: string,
    skip = 0,
    limit = 100
  ): Promise<RegistrationListResponse> {
    const params = new URLSearchParams();
    if (status) params.append('status', status);
    params.append('skip', skip.toString());
    params.append('limit', limit.toString());

    const response = await fetch(
      `${API_BASE}/admin/registrations?${params}`,
      {
        headers: {
          'Content-Type': 'application/json',
        },
      }
    );

    if (!response.ok) {
      throw new Error('Failed to fetch registrations');
    }

    return response.json();
  },

  /**
   * Get single registration by ID
   */
  async getRegistration(id: number): Promise<DeviceRegistration> {
    const response = await fetch(
      `${API_BASE}/admin/registrations/${id}`,
      {
        headers: {
          'Content-Type': 'application/json',
        },
      }
    );

    if (!response.ok) {
      throw new Error('Failed to fetch registration');
    }

    return response.json();
  },

  /**
   * Approve a device registration
   * Returns UUID and MQTT credentials
   */
  async approveRegistration(
    id: number,
    approvedBy: string
  ): Promise<ApprovalResponse> {
    const response = await fetch(
      `${API_BASE}/admin/registrations/${id}/approve`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ approved_by: approvedBy }),
      }
    );

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to approve registration');
    }

    return response.json();
  },

  /**
   * Reject a device registration
   * Requires rejection reason
   */
  async rejectRegistration(
    id: number,
    rejectedBy: string,
    rejectionReason: string
  ): Promise<{ id: number; device_id: string; status: string; rejection_reason: string }> {
    const response = await fetch(
      `${API_BASE}/admin/registrations/${id}/reject`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          rejected_by: rejectedBy,
          rejection_reason: rejectionReason,
        }),
      }
    );

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to reject registration');
    }

    return response.json();
  },
};
