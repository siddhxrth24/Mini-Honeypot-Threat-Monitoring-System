import React, { useEffect, useState } from 'react';
import { Search, RotateCcw } from 'lucide-react';
import { fetchEvents } from '../services/api';
import ThreatBadge from './ThreatBadge';

export default function EventInvestigation({ refreshKey, onSelectIP }) {
  const [filters, setFilters] = useState({
    source_ip: '',
    username: '',
    auth_status: '',
    threat_level: '',
    start_date: '',
    end_date: '',
  });
  const [events, setEvents] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const loadEvents = async (activeFilters = filters) => {
    setLoading(true);
    setError(null);
    try {
      const params = { ...activeFilters, limit: 50 };
      if (params.start_date) params.start_date = new Date(params.start_date).toISOString();
      if (params.end_date) params.end_date = new Date(params.end_date).toISOString();
      const res = await fetchEvents(params);
      setEvents(res.events || []);
      setTotal(res.total || 0);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to query events.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvents();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [refreshKey]);

  const handleSubmit = (e) => {
    e.preventDefault();
    loadEvents(filters);
  };

  const handleReset = () => {
    const empty = {
      source_ip: '',
      username: '',
      auth_status: '',
      threat_level: '',
      start_date: '',
      end_date: '',
    };
    setFilters(empty);
    loadEvents(empty);
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Search className="w-4 h-4 text-sky-400" />
          <h3 className="text-sm font-semibold text-slate-200">
            Event Investigation ({total} matching)
          </h3>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3 mb-4">
        <input
          type="text"
          placeholder="Filter by IP..."
          value={filters.source_ip}
          onChange={(e) => setFilters({ ...filters, source_ip: e.target.value })}
          className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-100"
        />
        <input
          type="text"
          placeholder="Filter by username..."
          value={filters.username}
          onChange={(e) => setFilters({ ...filters, username: e.target.value })}
          className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-100"
        />
        <select
          value={filters.auth_status}
          onChange={(e) => setFilters({ ...filters, auth_status: e.target.value })}
          className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-100"
        >
          <option value="">All Auth Status</option>
          <option value="Failed">Failed</option>
          <option value="Success">Success</option>
        </select>
        <select
          value={filters.threat_level}
          onChange={(e) => setFilters({ ...filters, threat_level: e.target.value })}
          className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-100"
        >
          <option value="">All Threat Levels</option>
          <option value="Normal">Normal</option>
          <option value="Suspicious">Suspicious</option>
          <option value="High Risk">High Risk</option>
        </select>
        <input
          type="datetime-local"
          value={filters.start_date}
          onChange={(e) => setFilters({ ...filters, start_date: e.target.value })}
          className="bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-100"
          title="Start Date"
        />
        <div className="flex gap-2">
          <button
            type="submit"
            className="flex-1 px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-xs font-medium text-white"
          >
            Search
          </button>
          <button
            type="button"
            onClick={handleReset}
            className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-300"
            title="Reset filters"
          >
            <RotateCcw className="w-3.5 h-3.5" />
          </button>
        </div>
      </form>

      {loading && <p className="text-xs text-slate-400 py-4">Loading events...</p>}
      {error && <p className="text-xs text-red-400 py-4">{error}</p>}

      {!loading && !error && (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 uppercase">
                <th className="py-2 px-3">Timestamp (UTC)</th>
                <th className="py-2 px-3">Source IP</th>
                <th className="py-2 px-3">Username</th>
                <th className="py-2 px-3">Status</th>
                <th className="py-2 px-3">Source</th>
                <th className="py-2 px-3">Threat</th>
                <th className="py-2 px-3">Reason</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {events.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-500">
                    No events match the current filters.
                  </td>
                </tr>
              ) : (
                events.map((ev) => (
                  <tr key={ev.id} className="hover:bg-slate-800/40">
                    <td className="py-2 px-3 font-mono text-slate-300">
                      {new Date(ev.timestamp).toISOString().replace('T', ' ').slice(0, 19)}
                    </td>
                    <td className="py-2 px-3">
                      <button
                        type="button"
                        onClick={() => onSelectIP(ev.source_ip)}
                        className="text-sky-400 hover:underline font-mono"
                      >
                        {ev.source_ip}
                      </button>
                    </td>
                    <td className="py-2 px-3 font-mono text-slate-200">{ev.username}</td>
                    <td className="py-2 px-3">
                      <span
                        className={
                          ev.auth_status === 'Success' ? 'text-emerald-400' : 'text-rose-400'
                        }
                      >
                        {ev.auth_status}
                      </span>
                    </td>
                    <td className="py-2 px-3 text-slate-400">{ev.event_source}</td>
                    <td className="py-2 px-3">
                      <ThreatBadge level={ev.threat_level} />
                    </td>
                    <td className="py-2 px-3 text-slate-300 max-w-sm">{ev.threat_reason}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
