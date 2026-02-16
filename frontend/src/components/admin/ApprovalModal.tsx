/**
 * Approval Modal Component
 * Modal for approving or rejecting device registrations
 */

import { useState } from 'react';
import type { DeviceRegistration } from '../../types/device-registration';

interface ApprovalModalProps {
  registration: DeviceRegistration;
  onApprove: (registration: DeviceRegistration, approvedBy: string) => Promise<void>;
  onReject: (registration: DeviceRegistration, rejectedBy: string, reason: string) => Promise<void>;
  onClose: () => void;
}

export const ApprovalModal = ({
  registration,
  onApprove,
  onReject,
  onClose
}: ApprovalModalProps) => {
  const [action, setAction] = useState<'approve' | 'reject' | null>(null);
  const [adminName, setAdminName] = useState('');
  const [rejectionReason, setRejectionReason] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async () => {
    if (!adminName.trim()) {
      alert('Please enter your name');
      return;
    }

    if (action === 'reject' && !rejectionReason.trim()) {
      alert('Please enter rejection reason');
      return;
    }

    setSubmitting(true);
    try {
      if (action === 'approve') {
        await onApprove(registration, adminName);
      } else if (action === 'reject') {
        await onReject(registration, adminName, rejectionReason);
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Review Registration Request</h2>
          <button className="close-btn" onClick={onClose}>✕</button>
        </div>

        <div className="modal-body">
          <div className="registration-details">
            <h3>Device Information</h3>
            <div className="detail-row">
              <span className="label">Device ID:</span>
              <span className="value">{registration.device_id}</span>
            </div>
            <div className="detail-row">
              <span className="label">API Version:</span>
              <span className="value">{registration.api_version}</span>
            </div>
            <div className="detail-row">
              <span className="label">Request Time:</span>
              <span className="value">{new Date(registration.request_timestamp).toLocaleString()}</span>
            </div>
            <div className="detail-row">
              <span className="label">Timezone:</span>
              <span className="value">{registration.request_timezone}</span>
            </div>
          </div>

          {registration.status === 'pending' && !action && (
            <div className="action-buttons">
              <button
                className="btn-approve"
                onClick={() => setAction('approve')}
              >
                Approve
              </button>
              <button
                className="btn-reject"
                onClick={() => setAction('reject')}
              >
                Reject
              </button>
            </div>
          )}

          {action && (
            <div className="action-form">
              <div className="form-group">
                <label htmlFor="adminName">Your Name:</label>
                <input
                  type="text"
                  id="adminName"
                  value={adminName}
                  onChange={(e) => setAdminName(e.target.value)}
                  placeholder="Enter your name"
                  disabled={submitting}
                />
              </div>

              {action === 'reject' && (
                <div className="form-group">
                  <label htmlFor="rejectionReason">Rejection Reason:</label>
                  <textarea
                    id="rejectionReason"
                    value={rejectionReason}
                    onChange={(e) => setRejectionReason(e.target.value)}
                    placeholder="Why is this registration being rejected?"
                    rows={4}
                    disabled={submitting}
                  />
                </div>
              )}

              <div className="form-actions">
                <button
                  className="btn-submit"
                  onClick={handleSubmit}
                  disabled={submitting}
                >
                  {submitting ? 'Processing...' : `Confirm ${action === 'approve' ? 'Approval' : 'Rejection'}`}
                </button>
                <button
                  className="btn-cancel"
                  onClick={() => setAction(null)}
                  disabled={submitting}
                >
                  Cancel
                </button>
              </div>
            </div>
          )}

          {registration.status === 'approved' && registration.device_uuid && (
            <div className="approved-info">
              <h3>Approved Information</h3>
              <div className="detail-row">
                <span className="label">Device UUID:</span>
                <span className="value uuid">{registration.device_uuid}</span>
              </div>
              <div className="detail-row">
                <span className="label">Approved By:</span>
                <span className="value">{registration.approved_by}</span>
              </div>
              <div className="detail-row">
                <span className="label">Approved At:</span>
                <span className="value">{registration.approved_at ? new Date(registration.approved_at).toLocaleString() : '—'}</span>
              </div>
            </div>
          )}

          {registration.status === 'rejected' && (
            <div className="rejected-info">
              <h3>Rejection Details</h3>
              <div className="detail-row">
                <span className="label">Rejected By:</span>
                <span className="value">{registration.rejected_by}</span>
              </div>
              <div className="detail-row">
                <span className="label">Rejected At:</span>
                <span className="value">{registration.rejected_at ? new Date(registration.rejected_at).toLocaleString() : '—'}</span>
              </div>
              <div className="detail-row">
                <span className="label">Reason:</span>
                <span className="value">{registration.rejection_reason}</span>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
