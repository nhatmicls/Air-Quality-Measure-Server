/**
 * Device Registration Dashboard
 * Admin interface for managing device registration requests
 */

import { useState, useEffect } from 'react';
import './DeviceRegistrationDashboard.css';
import { deviceRegistrationApi } from '../../api/device-registration';
import type { DeviceRegistration, ApprovalResponse } from '../../types/device-registration';
import { RegistrationList } from './RegistrationList';
import { ApprovalModal } from './ApprovalModal';
import { SuccessModal } from './SuccessModal';

export const DeviceRegistrationDashboard = () => {
  const [registrations, setRegistrations] = useState<DeviceRegistration[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedRegistration, setSelectedRegistration] = useState<DeviceRegistration | null>(null);
  const [approvalSuccess, setApprovalSuccess] = useState<ApprovalResponse | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>('pending');

  // Load registrations
  const loadRegistrations = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await deviceRegistrationApi.listRegistrations(statusFilter);
      setRegistrations(response.registrations);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load registrations');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRegistrations();
  }, [statusFilter]);

  // Handle approval
  const handleApprove = async (registration: DeviceRegistration, approvedBy: string) => {
    try {
      const response = await deviceRegistrationApi.approveRegistration(
        registration.id,
        approvedBy
      );
      setApprovalSuccess(response);
      setSelectedRegistration(null);
      await loadRegistrations();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to approve registration');
    }
  };

  // Handle rejection
  const handleReject = async (
    registration: DeviceRegistration,
    rejectedBy: string,
    reason: string
  ) => {
    try {
      await deviceRegistrationApi.rejectRegistration(
        registration.id,
        rejectedBy,
        reason
      );
      setSelectedRegistration(null);
      await loadRegistrations();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to reject registration');
    }
  };

  return (
    <div className="registration-dashboard">
      <div className="dashboard-header">
        <h1>Device Registration Management</h1>
        <p>Review and approve device registration requests</p>
      </div>

      {/* Status Filter */}
      <div className="filter-bar">
        <button
          className={`filter-btn ${statusFilter === 'pending' ? 'active' : ''}`}
          onClick={() => setStatusFilter('pending')}
        >
          Pending
        </button>
        <button
          className={`filter-btn ${statusFilter === 'approved' ? 'active' : ''}`}
          onClick={() => setStatusFilter('approved')}
        >
          Approved
        </button>
        <button
          className={`filter-btn ${statusFilter === 'rejected' ? 'active' : ''}`}
          onClick={() => setStatusFilter('rejected')}
        >
          Rejected
        </button>
        <button
          className={`filter-btn ${statusFilter === '' ? 'active' : ''}`}
          onClick={() => setStatusFilter('')}
        >
          All
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="error-message">
          {error}
          <button onClick={() => setError(null)}>✕</button>
        </div>
      )}

      {/* Registration List */}
      {loading ? (
        <div className="loading">Loading registrations...</div>
      ) : (
        <RegistrationList
          registrations={registrations}
          onSelectRegistration={setSelectedRegistration}
        />
      )}

      {/* Approval/Rejection Modal */}
      {selectedRegistration && (
        <ApprovalModal
          registration={selectedRegistration}
          onApprove={handleApprove}
          onReject={handleReject}
          onClose={() => setSelectedRegistration(null)}
        />
      )}

      {/* Success Modal */}
      {approvalSuccess && (
        <SuccessModal
          approvalData={approvalSuccess}
          onClose={() => setApprovalSuccess(null)}
        />
      )}
    </div>
  );
};
