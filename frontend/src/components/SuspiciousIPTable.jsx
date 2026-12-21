import React from 'react';
import { ShieldAlert } from 'lucide-react';
import ThreatBadge from './ThreatBadge';

export default function SuspiciousIPTable({ suspiciousIPs, onSelectIP }) {
  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <ShieldAlert className="w-4 h-4 text-amber-400" />
        <h3 className="text-sm font-semibold text-slate-200">
          Suspicious IP Monitor
        </h3>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-800 text-slate-400 uppercase tracking-wider">
              <th className="py-2.5 px-3">IP Address</th>
              <th className="py-2.5 px-3">Total</th>
              <th className="py-2.5 px-3">Failed</th>
              <th className="py-2.5 px-3">First Observed</th>
              <th className="py-2.5 px-3">Last Observed</th>
              <th className="py-2.5 px-3">Classification</th>
              <th className="py-2.5 px-3">Reason for Flagging</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {suspiciousIPs.length === 0 ? (
              <tr>
                <td colSpan={7} className="py-8 text-center text-slate-500">
                  No suspicious or high-risk IP addresses detected yet.
                </td>
              </tr>
            ) : (
              suspiciousIPs.map((item) => (
                <tr key={item.source_ip} className="hover:bg-slate-800/40 transition">
                  <td className="py-2.5 px-3">
                    <button
                      type="button"
                      onClick={() => onSelectIP(item.source_ip)}
                      className="text-sky-400 hover:text-sky-300 font-mono font-medium hover:underline"
                    >
                      {item.source_ip}
                    </button>
                  </td>
                  <td className="py-2.5 px-3 text-slate-200 tabular-nums">
                    {item.total_attempts}
                  </td>
                  <td className="py-2.5 px-3 text-rose-400 tabular-nums">
                    {item.failed_attempts}
                  </td>
                  <td className="py-2.5 px-3 text-slate-400 font-mono">
                    {new Date(item.first_observed).toISOString().slice(0, 19).replace('T', ' ')}
                  </td>
                  <td className="py-2.5 px-3 text-slate-400 font-mono">
                    {new Date(item.last_observed).toISOString().slice(0, 19).replace('T', ' ')}
                  </td>
                  <td className="py-2.5 px-3">
                    <ThreatBadge level={item.threat_level} />
                  </td>
                  <td className="py-2.5 px-3 text-slate-300 max-w-md">{item.reason}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
