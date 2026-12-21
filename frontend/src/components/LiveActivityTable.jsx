import React from 'react';
import { Radio } from 'lucide-react';
import ThreatBadge from './ThreatBadge';

export default function LiveActivityTable({
  events,
  pollIntervalMs,
  onPollIntervalChange,
  onSelectIP,
}) {
  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div>
          <div className="flex items-center gap-2">
            <Radio className="w-4 h-4 text-emerald-400 animate-pulse" />
            <h3 className="text-sm font-semibold text-slate-200">
              Live Activity Monitor
            </h3>
          </div>
          <p className="text-xs text-slate-400 mt-0.5">
            Polling-based updates (every {pollIntervalMs / 1000}s) — not real-time streaming.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <label className="text-xs text-slate-400">Poll interval:</label>
          <select
            value={pollIntervalMs}
            onChange={(e) => onPollIntervalChange(Number(e.target.value))}
            className="bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1 text-xs text-slate-200"
          >
            <option value={3000}>3s</option>
            <option value={5000}>5s</option>
            <option value={10000}>10s</option>
            <option value={30000}>30s</option>
          </select>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-800 text-slate-400 uppercase tracking-wider">
              <th className="py-2.5 px-3">Timestamp (UTC)</th>
              <th className="py-2.5 px-3">Source IP</th>
              <th className="py-2.5 px-3">Username</th>
              <th className="py-2.5 px-3">Auth Status</th>
              <th className="py-2.5 px-3">Threat Level</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {events.length === 0 ? (
              <tr>
                <td colSpan={5} className="py-8 text-center text-slate-500">
                  No recent events recorded. Use the simulator above to generate activity.
                </td>
              </tr>
            ) : (
              events.slice(0, 12).map((ev) => (
                <tr key={ev.id} className="hover:bg-slate-800/40 transition">
                  <td className="py-2.5 px-3 text-slate-300 font-mono">
                    {new Date(ev.timestamp).toISOString().replace('T', ' ').slice(0, 19)}
                  </td>
                  <td className="py-2.5 px-3">
                    <button
                      type="button"
                      onClick={() => onSelectIP(ev.source_ip)}
                      className="text-sky-400 hover:text-sky-300 font-mono underline-offset-2 hover:underline"
                    >
                      {ev.source_ip}
                    </button>
                  </td>
                  <td className="py-2.5 px-3 text-slate-200 font-mono">{ev.username}</td>
                  <td className="py-2.5 px-3">
                    <span
                      className={
                        ev.auth_status === 'Success' ? 'text-emerald-400' : 'text-rose-400'
                      }
                    >
                      {ev.auth_status}
                    </span>
                  </td>
                  <td className="py-2.5 px-3">
                    <ThreatBadge level={ev.threat_level} />
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
