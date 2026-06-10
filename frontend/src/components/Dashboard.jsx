import { useState } from 'react';

const API_BASE = 'http://localhost:8000/api';

export default function Dashboard() {
  const [isScanning, setIsScanning] = useState(false);
  const [updates, setUpdates] = useState([]);
  const [toast, setToast] = useState(null);

  const showToast = (msg, type = 'success') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  };

  const handleScan = async () => {
    setIsScanning(true);
    try {
      const res = await fetch(`${API_BASE}/scan`);
      const data = await res.json();
      
      if (res.ok) {
        setUpdates(data.updates || []);
        showToast(`${data.message}`, 'success');
      } else {
        showToast(data.detail || 'Failed to scan inbox', 'error');
      }
    } catch (err) {
      showToast('Connection error. Is backend running?', 'error');
    } finally {
      setIsScanning(false);
    }
  };

  return (
    <div className="glass-panel">
      <div className="dashboard-header">
        <h2>Live Monitor</h2>
        <button 
          className="btn-primary" 
          onClick={handleScan}
          disabled={isScanning}
        >
          {isScanning ? 'Scanning Inbox...' : 'Scan Now'}
        </button>
      </div>

      <div className="table-container">
        {updates.length === 0 ? (
          <div className="empty-state">
            <p>No recent matches found. Click 'Scan Now' to check inbox.</p>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Subject</th>
                <th>Match</th>
                <th>Target Sheet</th>
                <th>Updates Applied</th>
              </tr>
            </thead>
            <tbody>
              {updates.map((u, i) => (
                <tr key={i}>
                  <td>{u.email_date}</td>
                  <td>{u.email_subject.substring(0, 40)}{u.email_subject.length > 40 ? '...' : ''}</td>
                  <td>
                    <span className="status-badge status-success">
                      {u.match_type}: {u.match_value}
                    </span>
                  </td>
                  <td>{u.sheet} (Row {u.row})</td>
                  <td>
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                      {u.proposed_complain_status && <div>Complain: {u.proposed_complain_status}</div>}
                      {u.proposed_approval_status && <div>Approval: {u.proposed_approval_status}</div>}
                      {u.proposed_payment_status && <div>Payment: {u.proposed_payment_status}</div>}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {toast && (
        <div className={`toast ${toast.type}`}>
          {toast.msg}
        </div>
      )}
    </div>
  );
}
