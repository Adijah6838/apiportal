import os, json

os.makedirs("frontend/src", exist_ok=True)

pkg = {
  "name": "api-portal-frontend", "private": True, "version": "1.0.0", "type": "module",
  "scripts": {"dev": "vite"},
  "dependencies": {"react": "^18.2.0", "react-dom": "^18.2.0", "axios": "^1.6.0"},
  "devDependencies": {"@types/react": "^18.2.0", "@types/react-dom": "^18.2.0", "@vitejs/plugin-react": "^4.2.0", "typescript": "^5.2.0", "vite": "^5.0.0"}
}
with open("frontend/package.json", "w") as f: json.dump(pkg, f, indent=2)

with open("frontend/Dockerfile", "w") as f:
    f.write("""FROM node:20-alpine\nWORKDIR /app\nCOPY package*.json ./\nRUN npm install\nCOPY . .\nEXPOSE 5183\nCMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]""")

with open("frontend/vite.config.ts", "w") as f:
    f.write("""import { defineConfig } from 'vite'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({ plugins: [react()], server: { host: true, port: 5183 } })""")

with open("frontend/index.html", "w") as f:
    f.write("""<!doctype html><html><head><title>API Portal</title></head><body><div id="root"></div><script type="module" src="/src/main.tsx"></script></body></html>""")

with open("frontend/src/main.tsx", "w") as f:
    f.write("""import React from 'react'\nimport ReactDOM from 'react-dom/client'\nimport App from './App'\nReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode><App /></React.StrictMode>)""")

app_tsx = """import { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8007';

function App() {
  const [apiKey, setApiKey] = useState('');
  const [logs, setLogs] = useState<any[]>([]);
  const [gatewayResponse, setGatewayResponse] = useState('');

  const fetchAnalytics = async () => {
    try {
      const res = await axios.get(`${API_URL}/api/analytics`);
      setLogs(res.data);
    } catch (err) { console.error(err); }
  };

  useEffect(() => {
    fetchAnalytics();
    const interval = setInterval(fetchAnalytics, 3000);
    return () => clearInterval(interval);
  }, []);

  const generateKey = async () => {
    try {
      const res = await axios.post(`${API_URL}/api/keys`);
      setApiKey(res.data.api_key);
    } catch (err) { alert('Failed to generate key'); }
  };

  const testGateway = async () => {
    try {
      setGatewayResponse('Loading...');
      const res = await axios.get(`${API_URL}/gateway/`, { headers: { 'X-API-Key': apiKey } });
      setGatewayResponse(JSON.stringify(res.data, null, 2));
    } catch (err: any) {
      setGatewayResponse(err.response?.data || 'Error');
    }
  };

  return (
    <div style={{ padding: '20px', fontFamily: 'monospace', background: '#1e1e1e', color: 'white', minHeight: '100vh' }}>
      <h1>Enterprise API Gateway</h1>
      <div style={{ display: 'flex', gap: '20px' }}>
        <div style={{ flex: 1, background: '#2d2d2d', padding: '20px', borderRadius: '8px' }}>
          <h2>1. Generate API Key</h2>
          <button onClick={generateKey} style={{ padding: '10px', background: '#007bff', color: 'white', border: 'none', cursor: 'pointer' }}>Generate New Key</button>
          {apiKey && (
            <div style={{ marginTop: '20px' }}>
              <p>Your Key (Save this!):</p>
              <code style={{ background: '#000', padding: '10px', display: 'block', wordBreak: 'break-all' }}>{apiKey}</code>
            </div>
          )}
          <h2 style={{ marginTop: '40px' }}>2. Test Gateway</h2>
          <button onClick={testGateway} style={{ padding: '10px', background: '#28a745', color: 'white', border: 'none', cursor: 'pointer' }}>Send Request via Gateway</button>
          {gatewayResponse && <pre style={{ background: '#000', padding: '10px', marginTop: '10px', maxHeight: '200px', overflowY: 'auto' }}>{gatewayResponse}</pre>}
        </div>
        <div style={{ flex: 1, background: '#2d2d2d', padding: '20px', borderRadius: '8px' }}>
          <h2>Live Analytics</h2>
          <table style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse' }}>
            <thead><tr style={{ borderBottom: '1px solid #555' }}><th style={{ padding: '5px' }}>Status</th><th>Latency</th></tr></thead>
            <tbody>
              {logs.map((log, i) => (
                <tr key={i} style={{ borderBottom: '1px solid #333' }}>
                  <td style={{ padding: '5px', color: log.status === 200 ? '#4caf50' : '#ff6b6b' }}>{log.status}</td>
                  <td>{log.latency} ms</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
export default App;"""
with open("frontend/src/App.tsx", "w") as f: f.write(app_tsx)
print("Frontend created!")
