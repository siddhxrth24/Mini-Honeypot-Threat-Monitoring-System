import React, { useState } from 'react';
import { Terminal, Zap, Repeat } from 'lucide-react';
import {
  generateSampleAttacks,
  simulateRepeatedLogin,
  simulateSingleLogin,
} from '../services/api';

export default function SimulationPanel({ onSimulated }) {
  const [ip, setIp] = useState('185.220.101.42');
  const [username, setUsername] = useState('root');
  const [authStatus, setAuthStatus] = useState('Failed');
  const [burstCount, setBurstCount] = useState(6);
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState(null);

  const handleSingle = async (e) => {
    e.preventDefault();
    setBusy(true);
    setFeedback(null);
    try {
      const res = await simulateSingleLogin({
        source_ip: ip,
        username,
        auth_status: authStatus,
        event_source: 'simulated',
      });
      setFeedback(`Recorded ${res.auth_status} attempt for ${res.username}@${res.source_ip} (${res.threat_level})`);
      onSimulated?.();
    } catch (err) {
      setFeedback(err.response?.data?.detail || 'Failed to simulate login attempt.');
    } finally {
      setBusy(false);
    }
  };

  const handleBurst = async () => {
    setBusy(true);
    setFeedback(null);
    try {
      const res = await simulateRepeatedLogin({
        source_ip: ip,
        username,
        count: Number(burstCount) || 6,
        auth_status: authStatus,
      });
      setFeedback(`Simulated ${res.length} repeated attempts from ${ip}.`);
      onSimulated?.();
    } catch (err) {
      setFeedback(err.response?.data?.detail || 'Failed to simulate repeated attempts.');
    } finally {
      setBusy(false);
    }
  };

  const handleSample = async () => {
    setBusy(true);
    setFeedback(null);
    try {
      const res = await generateSampleAttacks(25);
      setFeedback(`Generated ${res.length} realistic sample honeypot events.`);
      onSimulated?.();
    } catch (err) {
      setFeedback(err.response?.data?.detail || 'Failed to generate sample attacks.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-2">
          <Terminal className="w-4 h-4 text-sky-400" />
          <h3 className="text-sm font-semibold text-slate-200">
            SSH Honeypot Simulator
          </h3>
        </div>
        <button
          type="button"
          onClick={handleSample}
          disabled={busy}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-xs font-medium text-white transition"
        >
          <Zap className="w-3.5 h-3.5" />
          Generate 25 Sample Events
        </button>
      </div>

      <form onSubmit={handleSingle} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        <input
          type="text"
          value={ip}
          onChange={(e) => setIp(e.target.value)}
          placeholder="Source IP"
          className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-sky-500"
          required
        />
        <input
          type="text"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="Username"
          className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-sky-500"
          required
        />
        <select
          value={authStatus}
          onChange={(e) => setAuthStatus(e.target.value)}
          className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-sky-500"
        >
          <option value="Failed">Failed</option>
          <option value="Success">Success</option>
        </select>
        <div className="flex items-center gap-2">
          <input
            type="number"
            min={1}
            max={50}
            value={burstCount}
            onChange={(e) => setBurstCount(e.target.value)}
            className="w-20 bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-sm text-slate-100 focus:outline-none focus:border-sky-500"
            title="Repeated burst count"
          />
          <button
            type="button"
            onClick={handleBurst}
            disabled={busy}
            className="flex-1 inline-flex items-center justify-center gap-1 px-3 py-2 rounded-lg bg-amber-600/90 hover:bg-amber-500 disabled:opacity-50 text-xs font-medium text-white transition"
          >
            <Repeat className="w-3.5 h-3.5" />
            Burst
          </button>
        </div>
        <button
          type="submit"
          disabled={busy}
          className="px-4 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 disabled:opacity-50 text-xs font-medium text-white transition"
        >
          Simulate Single Attempt
        </button>
      </form>

      {feedback && (
        <p className="mt-3 text-xs text-slate-300 bg-slate-950/70 border border-slate-800 rounded-lg px-3 py-2">
          {feedback}
        </p>
      )}
    </div>
  );
}
