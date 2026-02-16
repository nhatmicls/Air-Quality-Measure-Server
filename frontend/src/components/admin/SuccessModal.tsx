/**
 * Success Modal Component
 * Displays UUID and MQTT credentials after successful approval
 */

import { useState } from 'react';
import type { ApprovalResponse } from '../../types/device-registration';

interface SuccessModalProps {
  approvalData: ApprovalResponse;
  onClose: () => void;
}

export const SuccessModal = ({ approvalData, onClose }: SuccessModalProps) => {
  const [copied, setCopied] = useState<string | null>(null);

  const copyToClipboard = async (text: string, label: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(label);
      setTimeout(() => setCopied(null), 2000);
    } catch (err) {
      alert('Failed to copy to clipboard');
    }
  };

  const { device_uuid, device_id, mqtt_credentials } = approvalData;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content success-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header success">
          <h2>✓ Device Approved Successfully</h2>
          <button className="close-btn" onClick={onClose}>✕</button>
        </div>

        <div className="modal-body">
          <div className="success-message">
            <p>Device <strong>{device_id}</strong> has been approved and is now ready to connect.</p>
          </div>

          <div className="credentials-section">
            <h3>Device UUID</h3>
            <div className="credential-row">
              <code className="credential-value">{device_uuid}</code>
              <button
                className="copy-btn"
                onClick={() => copyToClipboard(device_uuid, 'uuid')}
              >
                {copied === 'uuid' ? '✓ Copied' : 'Copy'}
              </button>
            </div>
          </div>

          <div className="credentials-section">
            <h3>MQTT Connection Details</h3>

            <div className="credential-row">
              <span className="credential-label">Username:</span>
              <code className="credential-value">{mqtt_credentials.username}</code>
              <button
                className="copy-btn"
                onClick={() => copyToClipboard(mqtt_credentials.username, 'username')}
              >
                {copied === 'username' ? '✓ Copied' : 'Copy'}
              </button>
            </div>

            <div className="credential-row">
              <span className="credential-label">Password:</span>
              <code className="credential-value">{mqtt_credentials.password}</code>
              <button
                className="copy-btn"
                onClick={() => copyToClipboard(mqtt_credentials.password, 'password')}
              >
                {copied === 'password' ? '✓ Copied' : 'Copy'}
              </button>
            </div>

            <div className="credential-row">
              <span className="credential-label">Topic:</span>
              <code className="credential-value">{mqtt_credentials.topic}</code>
              <button
                className="copy-btn"
                onClick={() => copyToClipboard(mqtt_credentials.topic, 'topic')}
              >
                {copied === 'topic' ? '✓ Copied' : 'Copy'}
              </button>
            </div>

            <div className="credential-row">
              <span className="credential-label">Broker:</span>
              <code className="credential-value">{mqtt_credentials.broker}</code>
              <button
                className="copy-btn"
                onClick={() => copyToClipboard(mqtt_credentials.broker, 'broker')}
              >
                {copied === 'broker' ? '✓ Copied' : 'Copy'}
              </button>
            </div>
          </div>

          <div className="warning-box">
            <strong>⚠️ Important:</strong> Make sure to save these credentials securely.
            The password will not be shown again.
          </div>

          <div className="modal-footer">
            <button className="btn-primary" onClick={onClose}>
              Done
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
