/**
 * Registration List Component
 * Displays table of device registration requests
 */

import type { DeviceRegistration } from '../../types/device-registration';

interface RegistrationListProps {
  registrations: DeviceRegistration[];
  onSelectRegistration: (registration: DeviceRegistration) => void;
}

export const RegistrationList = ({
  registrations,
  onSelectRegistration
}: RegistrationListProps) => {
  if (registrations.length === 0) {
    return (
      <div className="empty-state">
        <p>No registrations found</p>
      </div>
    );
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  const getStatusBadge = (status: string) => {
    const badgeClass = `status-badge status-${status}`;
    return <span className={badgeClass}>{status.toUpperCase()}</span>;
  };

  return (
    <div className="registration-list">
      <table className="registration-table">
        <thead>
          <tr>
            <th>Device ID</th>
            <th>Request Time</th>
            <th>Timezone</th>
            <th>API Version</th>
            <th>Status</th>
            <th>UUID</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {registrations.map((reg) => (
            <tr key={reg.id}>
              <td className="device-id">{reg.device_id}</td>
              <td>{formatDate(reg.request_timestamp)}</td>
              <td>{reg.request_timezone}</td>
              <td>{reg.api_version}</td>
              <td>{getStatusBadge(reg.status)}</td>
              <td className="uuid">{reg.device_uuid || '—'}</td>
              <td>
                {reg.status === 'pending' && (
                  <button
                    className="action-btn"
                    onClick={() => onSelectRegistration(reg)}
                  >
                    Review
                  </button>
                )}
                {reg.status === 'approved' && (
                  <button
                    className="action-btn view"
                    onClick={() => onSelectRegistration(reg)}
                  >
                    View Details
                  </button>
                )}
                {reg.status === 'rejected' && reg.rejection_reason && (
                  <button
                    className="action-btn view"
                    onClick={() => onSelectRegistration(reg)}
                    title={reg.rejection_reason}
                  >
                    View Reason
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
