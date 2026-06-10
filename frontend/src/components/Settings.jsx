import { useState, useEffect } from 'react';

const API_BASE = 'http://localhost:8000/api';

const appsScriptCode = `function doGet(e) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheets = ss.getSheets();
  var data = {};
  for (var i = 0; i < sheets.length; i++) {
    var name = sheets[i].getName();
    var values = sheets[i].getDataRange().getValues();
    data[name] = values;
  }
  return ContentService.createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  try {
    var payload = JSON.parse(e.postData.contents);
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var results = [];
    
    if (payload.updates && payload.updates.length > 0) {
      for (var k = 0; k < payload.updates.length; k++) {
        var upd = payload.updates[k];
        var sheet = ss.getSheetByName(upd.sheet);
        if (!sheet) {
          sheet = ss.insertSheet(upd.sheet);
        }
        
        if (upd.action === "update_row") {
          var row = parseInt(upd.row);
          for (var colIdx in upd.values) {
            sheet.getRange(row, parseInt(colIdx)).setValue(upd.values[colIdx]);
          }
          results.push("Updated row " + row + " in " + upd.sheet);
        } 
        else if (upd.action === "append_row") {
          var bValues = sheet.getRange("B:B").getValues();
          var lastRow = 0;
          for (var i = bValues.length - 1; i >= 0; i--) {
            if (bValues[i][0] !== "") {
              lastRow = i + 1;
              break;
            }
          }
          var newRow = lastRow + 1;
          for (var colIdx in upd.values) {
            sheet.getRange(newRow, parseInt(colIdx)).setValue(upd.values[colIdx]);
          }
          results.push("Appended row " + newRow + " in " + upd.sheet);
        }
      }
    }
    return ContentService.createTextOutput(JSON.stringify({success: true, results: results}))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({success: false, error: err.toString()}))
      .setMimeType(ContentService.MimeType.JSON);
  }
}`;

export default function Settings() {
  const [settings, setSettings] = useState({
    gmail_address: '',
    app_password: '',
    excel_file_path: '',
    google_sheets_url: '',
    search_query: '',
    last_sync_days: 30
  });
  const [isSaving, setIsSaving] = useState(false);
  const [toast, setToast] = useState(null);
  const [showInstructions, setShowInstructions] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    fetch(`${API_BASE}/settings`)
      .then(res => res.json())
      .then(data => setSettings(data))
      .catch(() => console.error("Could not load settings"));
  }, []);

  const showToast = (msg, type = 'success') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setSettings(prev => ({ ...prev, [name]: value }));
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      const res = await fetch(`${API_BASE}/settings`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(settings)
      });
      const data = await res.json();
      if (res.ok) {
        showToast('Settings saved successfully!');
      } else {
        showToast(data.detail || 'Failed to save', 'error');
      }
    } catch (err) {
      showToast('Connection error', 'error');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="glass-panel" style={{ maxWidth: '600px', margin: '0 auto' }}>
      <h2 style={{ marginBottom: '1.5rem' }}>Configuration</h2>
      
      <form onSubmit={handleSave}>
        <div className="form-group">
          <label>Gmail Address</label>
          <input 
            type="email" 
            name="gmail_address"
            className="form-control" 
            placeholder="you@gmail.com"
            value={settings.gmail_address}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-group">
          <label>App Password (16 characters)</label>
          <input 
            type="password" 
            name="app_password"
            className="form-control" 
            placeholder="abcd efgh ijkl mnop"
            value={settings.app_password}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Target Excel File Path</label>
          <input 
            type="text" 
            name="excel_file_path"
            className="form-control" 
            placeholder="C:/Users/.../ainy_updated.xlsx"
            value={settings.excel_file_path || ''}
            onChange={handleChange}
          />
          <small style={{ color: 'var(--text-secondary)', display: 'block', marginTop: '0.25rem' }}>
            Required if not using Google Sheets online sync.
          </small>
        </div>

        <div className="form-group">
          <label>Sync to Google Sheets (Web App URL)</label>
          <input 
            type="text" 
            name="google_sheets_url"
            className="form-control" 
            placeholder="https://script.google.com/macros/s/.../exec"
            value={settings.google_sheets_url || ''}
            onChange={handleChange}
          />
          <small style={{ color: 'var(--text-secondary)', display: 'block', marginTop: '0.25rem' }}>
            Optional. If configured, updates sync to your online Google Sheet instead of the local Excel file.
          </small>
        </div>

        <div className="form-group">
          <label>IMAP Search Query (Optional)</label>
          <input 
            type="text" 
            name="search_query"
            className="form-control" 
            value={settings.search_query}
            onChange={handleChange}
          />
        </div>

        <div className="form-group">
          <label>Days to Sync Back</label>
          <input 
            type="number" 
            name="last_sync_days"
            className="form-control" 
            value={settings.last_sync_days}
            onChange={handleChange}
            min="1"
            max="365"
          />
        </div>

        <button type="submit" className="btn-primary" disabled={isSaving} style={{ width: '100%' }}>
          {isSaving ? 'Saving...' : 'Save Settings'}
        </button>
      </form>

      <div className="instructions-container" style={{ marginTop: '2rem', borderTop: '1px solid rgba(255, 255, 255, 0.1)', paddingTop: '1.5rem' }}>
        <button 
          type="button" 
          className="btn-secondary" 
          style={{ width: '100%', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(255, 255, 255, 0.05)', border: '1px solid rgba(255, 255, 255, 0.1)', padding: '0.75rem 1rem', borderRadius: '8px', cursor: 'pointer', color: 'var(--text-primary)' }}
          onClick={() => setShowInstructions(!showInstructions)}
        >
          <span>🌐 Google Sheets Online Sync Setup Guide</span>
          <span>{showInstructions ? '▲' : '▼'}</span>
        </button>
        
        {showInstructions && (
          <div className="instructions-body" style={{ marginTop: '1rem', background: 'rgba(0, 0, 0, 0.2)', padding: '1rem', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.05)', fontSize: '0.9rem', lineHeight: '1.5' }}>
            <h4 style={{ margin: '0 0 0.5rem 0', color: '#646cff' }}>How to set up Online Google Sheets Sync:</h4>
            <ol style={{ paddingLeft: '1.2rem', margin: '0 0 1rem 0' }}>
              <li>Create a new <strong>Google Sheet</strong> (or import your Excel file to Google Sheets).</li>
              <li>Add sheets named exactly: <code>Jan 2026</code>, <code>Feb 2026</code>, <code>Mar 2026</code>, <code>April 2026</code>, <code>May 2026</code>, <code>June 2026</code>.</li>
              <li>Go to <strong>Extensions &gt; Apps Script</strong>.</li>
              <li>Delete any existing code, and paste the code below.</li>
              <li>Click <strong>Deploy &gt; New Deployment</strong>.</li>
              <li>Select type <strong>Web App</strong>. Set "Execute as" to <strong>Me</strong> and "Who has access" to <strong>Anyone</strong>.</li>
              <li>Click <strong>Deploy</strong>, copy the generated Web App URL, and paste it into the settings field above.</li>
            </ol>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
              <strong style={{ fontSize: '0.85rem' }}>Apps Script Code:</strong>
              <button 
                type="button" 
                className="btn-secondary" 
                style={{ fontSize: '0.8rem', padding: '0.25rem 0.5rem', background: copied ? 'rgba(76, 175, 80, 0.2)' : 'rgba(255, 255, 255, 0.1)', borderColor: copied ? '#4CAF50' : 'rgba(255, 255, 255, 0.2)' }}
                onClick={() => {
                  navigator.clipboard.writeText(appsScriptCode);
                  setCopied(true);
                  setTimeout(() => setCopied(false), 2000);
                }}
              >
                {copied ? '✓ Copied!' : 'Copy Code'}
              </button>
            </div>
            
            <pre style={{ margin: 0, padding: '0.75rem', background: 'rgba(0, 0, 0, 0.5)', borderRadius: '6px', overflowX: 'auto', maxHeight: '200px', fontSize: '0.8rem', border: '1px solid rgba(255, 255, 255, 0.1)' }}>
              <code>{appsScriptCode}</code>
            </pre>
          </div>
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
