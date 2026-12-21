import React, { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { fetchIPActivity } from '../services/api';
import ThreatBadge from './ThreatBadge';

export default function IPDetailModal({ ipAddress, onClose }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!ipAddress) return;
    let active = true;
    setLoading(true);
    setError(null);
    fetchIPActivity(ipAddress)
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err.response?.data?.detail || 'Failed to load IP activity.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [ipAddress]);

  if (!ipAddress) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-3xl w-full max-h-[85vh] flex flex-col shadow-2xl">
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800">
          <div>
            <h3 className="text-base font-semibold text-slate-100 font-mono">
              IP Investigation: {ipAddress}
            </h3>
            {data && (
              <div className="flex items-center gap-3 mt-1 text-xs text-slate-400">
                <ThreatBadge level={data.threat_level} />
                <span>{data.total_attempts} total attempts</span>
                <span>{data.failed_attempts} failed</span>
              </div>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-5 overflow-y-auto space-y-4">
          {loading && <p className="text-sm text-slate-400">Loading IP history...</p>}
          {error && <p className="text-sm text-red-400">{error}</p>}
          {data && (
            <>
              <div className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs text-slate-300">
                <span className="font-semibold text-slate-200">Assessment: </span>
                {data.reason}
              </div>

              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 uppercase">
                    <th className="py-2 px-2">Timestamp (UTC)</th>
                    <th className="py-2 px-2">Username</th>
                    <th className="py-2 px-2">Status</th>
                    <th className="py-2 px-2">Source</th>
                    <th className="py-2 px-2">Threat</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {data.events.map((ev) => (
                    <tr key={ev.id}>
                      <td className="py-2 px-2 font-mono text-slate-300">
                        {new Date(ev.timestamp).toISOString().replace('T', ' ').slice(0, 19)}
                      </td>
                      <td className="py-2 px-2 font-mono text-slate-200">{ev.username}</td>
                      <td className="py-2 px-2">
                        <span
                          className={
                            ev.auth_status === 'Success' ? 'text-emerald-400' : 'text-rose-400'
                          }
                        >
                          {ev.auth_status}
                        </span>
                      </td>
                      <td className="py-2 px-2 text-slate-400">{ev.event_source}</td>
                      <td className="py-2 px-2">
                        <ThreatBadge level={ev.threat_level} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
