/**
 * TypeScript types for device registration workflow
 */

export interface DeviceRegistration {
  id: number;
  device_id: string;
  api_version: string;
  request_timestamp: string;
  request_timezone: string;
  status: 'pending' | 'approved' | 'rejected';
  device_uuid?: string;
  approved_at?: string;
  approved_by?: string;
  rejected_at?: string;
  rejected_by?: string;
  rejection_reason?: string;
  created_at: string;
  updated_at: string;
}

export interface MQTTCredentials {
  username: string;
  password: string;
  topic: string;
  broker: string;
}

export interface ApprovalResponse {
  id: number;
  device_id: string;
  device_uuid: string;
  status: string;
  mqtt_credentials: MQTTCredentials;
}

export interface RegistrationListResponse {
  total: number;
  registrations: DeviceRegistration[];
}
